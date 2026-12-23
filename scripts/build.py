"""Build yearly reported dengue cases by country and territory from the newest OpenDengue release.

Source: the "national extract" of OpenDengue (London School of Hygiene and Tropical Medicine), CC BY 4.0,
https://github.com/OpenDengue/master-repo/tree/main/data/releases. The newest release folder is found by script.

The rule for a yearly total: add up the rows of the national extract that carry that place and year. OpenDengue has
already chosen one set of rows for each place and year (yearly, monthly or weekly; usually the source with the highest total),
so nothing is counted twice; this script checks that and stops if it is ever not so.

Writes data/cases-by-place.csv, data/cases-by-region.csv and data/same-places.csv.
Standard library only. Run: python3 scripts/build.py
"""
import csv
import datetime as dt
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.github.com/repos/OpenDengue/master-repo/contents/data/releases"
FULL_YEAR_DAYS = 358   # 51 weeks and a day: a year of 52 weekly rows has 364 days
PANEL_START = 2000     # same-places.csv: places with a full year of figures every year from here on

# UN M49 regions, every ISO 3166 code, so that a place new to a later release still finds its region
REGIONS = {
    "Africa": """DZA AGO BEN BWA IOT BFA BDI CPV CMR CAF TCD COM COG CIV COD DJI EGY GNQ ERI SWZ ETH ATF GAB GMB GHA GIN GNB
        KEN LSO LBR LBY MDG MWI MLI MRT MUS MYT MAR MOZ NAM NER NGA REU RWA SHN STP SEN SYC SLE SOM ZAF SSD SDN TGO TUN UGA
        TZA ESH ZMB ZWE""",
    "Americas": """AIA ATG ARG ABW BHS BRB BLZ BMU BOL BES BVT BRA VGB CAN CYM CHL COL CRI CUB CUW DMA DOM ECU SLV FLK GUF
        GRL GRD GLP GTM GUY HTI HND JAM MTQ MEX MSR NIC PAN PRY PER PRI BLM KNA LCA MAF SPM VCT SXM SGS SUR TTO TCA USA VIR
        URY VEN""",
    "Asia": """AFG ARM AZE BHR BGD BTN BRN KHM CHN HKG MAC TWN CYP PRK GEO IND IDN IRN IRQ ISR JPN JOR KAZ KWT KGZ LAO LBN
        MYS MDV MNG MMR NPL OMN PAK PHL QAT KOR SAU SGP LKA PSE SYR TJK THA TLS TUR TKM ARE UZB VNM YEM""",
    "Europe": """ALA ALB AND AUT BLR BEL BIH BGR HRV CZE DNK EST FRO FIN FRA DEU GIB GRC GGY VAT HUN ISL IRL IMN ITA JEY
        LVA LIE LTU LUX MLT MDA MCO MNE NLD MKD NOR POL PRT ROU RUS SMR SRB SVK SVN ESP SJM SWE CHE UKR GBR""",
    "Oceania": """ASM AUS CXR CCK COK FJI PYF GUM HMD KIR MHL FSM NRU NCL NZL NIU NFK MNP PLW PNG PCN WSM SLB TKL TON TUV
        UMI VUT WLF""",
}
REGION = {iso: region for region, codes in REGIONS.items() for iso in codes.split()}
NAMES = {
    "ATG": "Antigua and Barbuda", "BES": "Bonaire, Sint Eustatius and Saba", "BLM": "Saint Barthelemy", "BRN": "Brunei",
    "CIV": "Cote d'Ivoire", "COD": "Democratic Republic of the Congo", "FSM": "Micronesia", "GUF": "French Guiana",
    "IRN": "Iran", "KNA": "Saint Kitts and Nevis", "LAO": "Laos", "STP": "Sao Tome and Principe",
    "SXM": "Sint Maarten", "TCA": "Turks and Caicos Islands", "TLS": "Timor-Leste", "TTO": "Trinidad and Tobago",
    "TZA": "Tanzania", "USA": "United States", "VCT": "Saint Vincent and the Grenadines", "VGB": "British Virgin Islands",
    "VIR": "US Virgin Islands", "VNM": "Vietnam", "WLF": "Wallis and Futuna",
}
SOURCES = {
    "WHOPAHO": "Pan American Health Organization", "WHO": "World Health Organization",
    "WHOSEARO": "World Health Organization", "WHOWPRO": "World Health Organization",
    "WHOAFRO": "World Health Organization", "WHOEMRO": "World Health Organization", "MOH": "Health ministry or agency",
    "ECDC": "European Centre for Disease Prevention and Control", "AFRCDC": "Africa CDC", "LITERATURE": "Published paper",
    "TYCHO": "Project Tycho",
}
# Figures in the release that are clearly not that place's reported cases. We print them as released, say why in `note`
# and leave them out of the totals. Each is matched on its exact value, so a corrected figure is picked up again.
OTHER = "OpenDengue's other sources for this year say {}."
DOUBTFUL = {
    ("BOL", 1989): (5334, "Same figure as Brazil in this year. " + OTHER.format("0")),
    ("BOL", 1990): (40642, "Same figure as Brazil in this year. " + OTHER.format("0")),
    ("BOL", 1991): (97397, "Close to the 97,209 the same source gives for Brazil in this year. " + OTHER.format("0")),
    ("BOL", 1992): (3501, "Same figure as Brazil in this year. " + OTHER.format("0")),
    ("BOL", 1993): (6915, "Same figure as Brazil in this year. " + OTHER.format("0")),
    ("BOL", 1994): (54453, "Same figure as the same source gives for Brazil in this year. " + OTHER.format("0")),
    ("BES", 1985): (17483, "Close to the figure for Nicaragua in this year (17,476), and more than the islands' population."),
    ("BES", 1986): (484, "Same figure as Nicaragua in this year."),
    ("BES", 1988): (203, "Same figure as Nicaragua in this year. " + OTHER.format("0")),
    ("BES", 1989): (659, "Same figure as Nicaragua in this year. " + OTHER.format("0")),
    ("BES", 1990): (4137, "Same figure as Nicaragua in this year. " + OTHER.format("0")),
    ("BES", 1991): (1885, "Same figure as Nicaragua in this year. " + OTHER.format("0")),
    ("BES", 1992): (5495, "Same figure as Nicaragua in this year. " + OTHER.format("0")),
    ("BES", 1993): (20469, "Same figure as Nicaragua in 1994, and more than the islands' population."),
    ("PAN", 1994): (20469, "Same figure as Nicaragua in this year. " + OTHER.format("790")),
    ("SLV", 1993): (9015, "Same figure as Ecuador in this year. " + OTHER.format("245 to 248")),
    ("SLV", 1994): (8145, "Same figure as Ecuador in this year. " + OTHER.format("281")),
    ("ECU", 1988): (420025, "Includes a survey estimate of 420,000 infections in Guayaquil. " + OTHER.format("25")),
}


def fetch(url):
    headers = {"User-Agent": "DataHub (+https://datahub.io)"}
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for attempt in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code < 500:     # a refusal or a missing file: stop, do not retry
                raise
        except OSError:
            pass
        time.sleep(5 * (attempt + 1))
    raise SystemExit(f"could not fetch {url}")


def newest_release():
    """Return (release name, rows of its national extract)."""
    folders = [f["name"] for f in json.loads(fetch(API)) if f["type"] == "dir" and re.fullmatch(r"V\d+(\.\d+)*", f["name"])]
    assert folders, "no release folders found"
    release = max(folders, key=lambda n: [int(p) for p in n[1:].split(".")])
    files = [f for f in json.loads(fetch(f"{API}/{release}")) if re.fullmatch(r"National_extract_.*\.zip", f["name"])]
    assert len(files) == 1, [f["name"] for f in files]
    z = zipfile.ZipFile(io.BytesIO(fetch(files[0]["download_url"])))
    names = [n for n in z.namelist() if n.endswith(".csv") and "MACOSX" not in n]
    assert len(names) == 1, names
    return release, list(csv.DictReader(io.StringIO(z.read(names[0]).decode("utf-8-sig"))))


def yearly(rows):
    """One row per place and year."""
    need = {"adm_0_name", "adm_1_name", "ISO_A0", "calendar_start_date", "calendar_end_date", "Year", "dengue_total",
            "case_definition_standardised", "T_res", "UUID"}
    assert need <= set(rows[0]), sorted(need - set(rows[0]))
    groups, name_of = defaultdict(list), {}
    for r in rows:
        assert r["adm_1_name"] in ("NA", ""), r    # national rows only
        iso = r["ISO_A0"]
        assert iso in REGION, f"no region for {iso} {r['adm_0_name']}"
        assert name_of.setdefault(iso, r["adm_0_name"]) == r["adm_0_name"], r
        groups[(iso, int(r["Year"]))].append(r)
    out = []
    for (iso, year), g in groups.items():
        spans = sorted((dt.date.fromisoformat(r["calendar_start_date"]), dt.date.fromisoformat(r["calendar_end_date"])) for r in g)
        # The heart of the rule: one time resolution per place and year, and no day counted twice
        assert len({r["T_res"] for r in g}) == 1, (iso, year, "mixed resolutions")
        assert all(a[1] < b[0] for a, b in zip(spans, spans[1:])), (iso, year, "overlapping periods")
        cases = sum(float(r["dengue_total"]) for r in g)
        assert cases >= 0 and cases == int(cases), (iso, year, cases)
        days = sum((b - a).days + 1 for a, b in spans)
        ids = {re.sub(r"\s*\(.*\)$", "", r["UUID"]) for r in g}
        if len(ids) > 1:           # one id per week or month: keep the common part
            ids = {re.sub(r"-\d+$", "", i) for i in ids}
        sources = sorted({SOURCES[i.split("-")[0]] for i in ids})
        value, why = DOUBTFUL.get((iso, year), (None, ""))
        doubtful = value == int(cases)
        name = NAMES.get(iso) or name_of[iso].title().replace(" And ", " and ").replace(" Of ", " of ").replace(" The ", " the ")
        out.append({
            "iso3": iso, "place": name, "region": REGION[iso], "year": year, "cases": int(cases),
            "full_year": "yes" if days >= FULL_YEAR_DAYS else "no", "days_covered": days,
            "case_definition": "; ".join(sorted({r["case_definition_standardised"] for r in g})),
            "time_resolution": {"Year": "yearly", "Month": "monthly", "Week": "weekly"}[g[0]["T_res"]],
            "source": "; ".join(sources), "source_id": "; ".join(sorted(ids)),
            "in_totals": "no" if doubtful else "yes", "note": why if doubtful else "",
        })
    # A year that has only just been part-filled (few places with a full year) stays out of the totals
    by_year = defaultdict(list)
    for r in out:
        by_year[r["year"]].append(r)
    for g in by_year.values():
        if sum(r["full_year"] == "yes" for r in g) * 2 < len(g):
            for r in g:
                r["in_totals"] = "no"
                r["note"] = r["note"] or "Part-filled year."
    return sorted(out, key=lambda r: (r["place"], r["year"]))


def regions(places):
    acc = defaultdict(list)
    for r in places:
        if r["in_totals"] == "yes":
            acc[(r["year"], r["region"])].append(r)
            acc[(r["year"], "World")].append(r)
    order = ["World", *REGIONS]
    return [{"year": y, "region": reg, "cases": sum(r["cases"] for r in g), "places_listed": len(g),
             "places_with_cases": sum(r["cases"] > 0 for r in g), "places_full_year": sum(r["full_year"] == "yes" for r in g)}
            for (y, reg), g in sorted(acc.items(), key=lambda kv: (kv[0][0], order.index(kv[0][1])))]


def same_places(places):
    ok = [r for r in places if r["in_totals"] == "yes" and r["year"] >= PANEL_START]
    years = sorted({r["year"] for r in ok})
    full = defaultdict(set)
    for r in ok:
        if r["full_year"] == "yes":
            full[r["iso3"]].add(r["year"])
    panel = {iso for iso, ys in full.items() if ys == set(years)}
    return [{"year": y, "places": len(panel), "cases_same_places": sum(r["cases"] for r in ok if r["year"] == y and r["iso3"] in panel),
             "cases_all_places": sum(r["cases"] for r in ok if r["year"] == y)} for y in years]


def write(name, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    release, raw = newest_release()
    places = yearly(raw)
    assert len(raw) > 35000 and len(places) > 4500, (len(raw), len(places))
    assert places and min(r["year"] for r in places) == 1924 and len({r["iso3"] for r in places}) >= 143
    get = {(r["iso3"], r["year"]): r["cases"] for r in places}
    assert get[("BRA", 2024)] > 9_000_000 and get[("MEX", 2024)] > 500_000    # PAHO: 10,266,017 and 558,846
    reg, same = regions(places), same_places(places)
    for y in {r["year"] for r in reg}:
        g = {r["region"]: r["cases"] for r in reg if r["year"] == y}
        assert g.pop("World") == sum(g.values()), y
    assert same[0]["places"] >= 40 and all(r["cases_same_places"] <= r["cases_all_places"] for r in same)
    write("cases-by-place.csv", places)
    write("cases-by-region.csv", reg)
    write("same-places.csv", same)
    print(f"OpenDengue {release}: {len(raw)} rows -> {len(places)} place-years, {len({r['iso3'] for r in places})} places, "
          f"totals {reg[0]['year']}-{reg[-1]['year']}, {same[0]['places']} places in the same-places series")


if __name__ == "__main__":
    main()
