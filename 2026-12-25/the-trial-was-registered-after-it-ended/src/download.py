"""Download trial records from the ClinicalTrials.gov API v2.

Two cohorts, defined by intervention-name search:
  supplement : molecules sold over the counter on the biohacking shelf
               (core longevity set + wider shelf set, tagged separately)
  pharma     : modern prescription metabolic drugs, as the control group
               that lives under FDA results-reporting rules

Raw API responses are flattened to one row per trial and saved to
data/trials.csv.gz. A trial matching several molecules keeps the first
label and records all matches in `matched_queries`.
"""
import gzip
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://clinicaltrials.gov/api/v2/studies"

FIELDS = ",".join([
    "NCTId", "BriefTitle", "OverallStatus", "StatusVerifiedDate",
    "StartDate", "PrimaryCompletionDate", "CompletionDate",
    "StudyFirstPostDate", "ResultsFirstPostDate", "LastUpdatePostDate",
    "EnrollmentCount", "EnrollmentType", "LeadSponsorName",
    "LeadSponsorClass", "Phase", "StudyType", "IsFDARegulatedDrug",
    "HasResults", "Condition", "InterventionName", "InterventionType",
    "PrimaryOutcomeMeasure", "DesignAllocation", "DesignMasking",
    "DesignPrimaryPurpose", "HealthyVolunteers", "LocationCountry",
])

# (label, tier, [search terms])
SUPPLEMENT = [
    ("NMN", "core", ["nicotinamide mononucleotide", "NMN"]),
    ("Nicotinamide riboside", "core", ["nicotinamide riboside"]),
    ("Resveratrol", "core", ["resveratrol"]),
    ("Spermidine", "core", ["spermidine"]),
    ("Urolithin A", "core", ["urolithin A"]),
    ("Fisetin", "core", ["fisetin"]),
    ("Ashwagandha", "shelf", ["ashwagandha"]),
    ("Berberine", "shelf", ["berberine"]),
    ("Tongkat ali", "shelf", ["tongkat ali"]),
    ("Quercetin", "shelf", ["quercetin"]),
    ("Alpha-ketoglutarate", "shelf", ["alpha-ketoglutarate"]),
    ("N-acetylcysteine", "shelf", ["N-acetylcysteine"]),
    ("Astaxanthin", "shelf", ["astaxanthin"]),
    ("Curcumin", "shelf", ["curcumin"]),
    ("Collagen peptides", "shelf", ["collagen peptides"]),
    ("Creatine", "shelf", ["creatine monohydrate"]),
]
PHARMA = [
    ("Semaglutide", "pharma", ["semaglutide"]),
    ("Tirzepatide", "pharma", ["tirzepatide"]),
    ("Empagliflozin", "pharma", ["empagliflozin"]),
    ("Dapagliflozin", "pharma", ["dapagliflozin"]),
    ("Rosuvastatin", "pharma", ["rosuvastatin"]),
]


def fetch(term):
    out, token = [], None
    while True:
        params = {"query.intr": term, "pageSize": 1000, "format": "json",
                  "countTotal": "true", "fields": FIELDS}
        if token:
            params["pageToken"] = token
        for attempt in range(4):
            try:
                r = requests.get(BASE, params=params, timeout=90)
                r.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 3:
                    raise
                time.sleep(3 * (attempt + 1))
        j = r.json()
        out += j["studies"]
        token = j.get("nextPageToken")
        if not token:
            return out


def dstruct(sm, key):
    s = sm.get(key, {}) or {}
    return s.get("date"), s.get("type")


def flatten(study, cohort, label, tier):
    ps = study["protocolSection"]
    sm = ps.get("statusModule", {})
    dm = ps.get("designModule", {})
    om = ps.get("outcomesModule", {})
    im = ps.get("armsInterventionsModule", {})
    cm = ps.get("conditionsModule", {})
    lm = ps.get("contactsLocationsModule", {})
    em = ps.get("eligibilityModule", {})
    start, start_t = dstruct(sm, "startDateStruct")
    pc, pc_t = dstruct(sm, "primaryCompletionDateStruct")
    comp, _ = dstruct(sm, "completionDateStruct")
    first_post, _ = dstruct(sm, "studyFirstPostDateStruct")
    results_post, _ = dstruct(sm, "resultsFirstPostDateStruct")
    last_update, _ = dstruct(sm, "lastUpdatePostDateStruct")
    enroll = dm.get("enrollmentInfo", {}) or {}
    sponsor = ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    locations = lm.get("locations", []) or []
    return {
        "nct_id": ps["identificationModule"]["nctId"],
        "cohort": cohort,
        "molecule": label,
        "tier": tier,
        "title": ps["identificationModule"].get("briefTitle", ""),
        "status": sm.get("overallStatus"),
        "status_verified": sm.get("statusVerifiedDate"),
        "start_date": start, "start_date_type": start_t,
        "primary_completion_date": pc, "primary_completion_type": pc_t,
        "completion_date": comp,
        "first_post_date": first_post,
        "results_post_date": results_post,
        "last_update_date": last_update,
        "has_results": bool(study.get("hasResults")),
        "enrollment": enroll.get("count"),
        "enrollment_type": enroll.get("type"),
        "sponsor_name": sponsor.get("name"),
        "sponsor_class": sponsor.get("class"),
        "study_type": dm.get("studyType"),
        "phases": "|".join(dm.get("phases", []) or []),
        "allocation": (dm.get("designInfo", {}) or {}).get("allocation"),
        "masking": ((dm.get("designInfo", {}) or {}).get("maskingInfo", {}) or {}).get("masking"),
        "primary_purpose": (dm.get("designInfo", {}) or {}).get("primaryPurpose"),
        "fda_regulated_drug": ps.get("oversightModule", {}).get("isFdaRegulatedDrug"),
        "healthy_volunteers": em.get("healthyVolunteers"),
        "conditions": "|".join(cm.get("conditions", []) or []),
        "interventions": "|".join(i.get("name", "") for i in im.get("interventions", []) or []),
        "primary_outcomes": " || ".join(
            o.get("measure", "") for o in om.get("primaryOutcomes", []) or []),
        "n_primary_outcomes": len(om.get("primaryOutcomes", []) or []),
        "n_locations": len(locations),
        "countries": "|".join(sorted({l.get("country", "") for l in locations if l.get("country")})),
    }


def main():
    rows, seen = [], {}
    for cohort, specs in [("supplement", SUPPLEMENT), ("pharma", PHARMA)]:
        for label, tier, terms in specs:
            for term in terms:
                studies = fetch(term)
                print(f"{cohort:10s} {label:24s} term={term!r:38s} n={len(studies)}")
                for s in studies:
                    nct = s["protocolSection"]["identificationModule"]["nctId"]
                    if nct in seen:
                        seen[nct]["matched_queries"] += f"|{label}"
                        continue
                    row = flatten(s, cohort, label, tier)
                    row["matched_queries"] = label
                    seen[nct] = row
                    rows.append(row)
                time.sleep(0.3)
    df = pd.DataFrame(rows)
    out = ROOT / "data" / "trials.csv.gz"
    df.to_csv(out, index=False, compression="gzip")
    meta = {"downloaded_rows": len(df),
            "by_cohort": df["cohort"].value_counts().to_dict(),
            "by_molecule": df["molecule"].value_counts().to_dict()}
    (ROOT / "data" / "download_meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
