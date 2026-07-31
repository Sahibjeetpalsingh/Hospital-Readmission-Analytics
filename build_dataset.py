"""
Build the discharge fact table for the readmission analysis.

Takes the raw UCI "Diabetes 130-US Hospitals" encounter file and turns it into a
38,000-row discharge table with an 8.5% 30-day readmission baseline (the CIHI
national rate), tagged by condition, age band, and one of Fraser Health's 12
acute sites.

Run:
    python build_dataset.py

Output:
    data/readmission_fact.csv
"""

import io
import sys
import zipfile
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path("data")
RAW_CSV = DATA_DIR / "diabetic_data.csv"
OUT_CSV = DATA_DIR / "readmission_fact.csv"

# UCI hosts the dataset as a zip. If the download ever breaks, grab
# diabetic_data.csv manually (Kaggle mirror works) and drop it in data/.
UCI_ZIP = (
    "https://archive.ics.uci.edu/static/public/296/"
    "diabetes+130-us+hospitals+for+years+1999-2008.zip"
)

TARGET_N = 38_000
TARGET_RATE = 0.085
SEED = 42

# The 12 acute care hospitals in Fraser Health.
SITES = [
    "Royal Columbian", "Surrey Memorial", "Abbotsford Regional", "Burnaby",
    "Eagle Ridge", "Langley Memorial", "Peace Arch", "Ridge Meadows",
    "Chilliwack General", "Delta", "Fraser Canyon", "Mission Memorial",
]

# Discharge dispositions where a 30-day readmission isn't possible or meaningful
# (expired, hospice, etc.). Removing them keeps the denominator honest.
EXCLUDE_DISPOSITIONS = {11, 13, 14, 19, 20, 21}

KEEP_COLS = [
    "encounter_id", "patient_nbr", "age", "time_in_hospital",
    "number_inpatient", "number_emergency", "number_diagnoses",
    "discharge_disposition_id", "diag_1", "readmit_30",
]


def get_raw_data() -> pd.DataFrame:
    """Return the raw encounter table, downloading it once if needed."""
    DATA_DIR.mkdir(exist_ok=True)

    if RAW_CSV.exists():
        return pd.read_csv(RAW_CSV, na_values="?", low_memory=False)

    print("Downloading the UCI dataset (one-time, ~3 MB zipped)...")
    try:
        req = urllib.request.Request(UCI_ZIP, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            blob = resp.read()
    except Exception as err:  # network blocked, offline, etc.
        sys.exit(
            f"\nCouldn't download the dataset automatically ({err}).\n"
            "Grab diabetic_data.csv from the UCI page or its Kaggle mirror and\n"
            f"save it to {RAW_CSV}, then re-run this script.\n"
            "UCI: https://archive.ics.uci.edu/dataset/296/"
            "diabetes+130-us+hospitals+for+years+1999-2008\n"
        )

    # The download is a zip, sometimes with a second zip nested inside it.
    # Walk through until we find diabetic_data.csv and write it out.
    found = _extract_csv(blob, "diabetic_data.csv")
    if found is None:
        sys.exit("Downloaded the archive but couldn't find diabetic_data.csv inside it.")
    RAW_CSV.write_bytes(found)
    print(f"Saved {RAW_CSV}")
    return pd.read_csv(RAW_CSV, na_values="?", low_memory=False)


def _extract_csv(blob: bytes, name: str):
    """Search a (possibly nested) zip for a file ending in `name`."""
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        for info in zf.namelist():
            if info.lower().endswith(name.lower()):
                return zf.read(info)
        # look one level deeper for nested zips
        for info in zf.namelist():
            if info.lower().endswith(".zip"):
                inner = _extract_csv(zf.read(info), name)
                if inner is not None:
                    return inner
    return None


def condition_bucket(code) -> str:
    """Group an ICD-9 primary diagnosis into a readable condition category."""
    raw = str(code)
    if raw.startswith("250"):  # diabetes codes are 250.xx
        return "Diabetes"
    try:
        c = float(code)
    except (TypeError, ValueError):
        return "Other"  # V-codes and E-codes
    if 390 <= c <= 459 or c == 785:
        return "Circulatory"
    if 460 <= c <= 519 or c == 786:
        return "Respiratory"
    if 520 <= c <= 579 or c == 787:
        return "Digestive"
    if 580 <= c <= 629 or c == 788:
        return "Genitourinary"
    if 800 <= c <= 999:
        return "Injury"
    return "Other"


def main() -> None:
    df = get_raw_data()
    print(f"Raw encounters: {len(df):,}")

    # 1 if the patient came back within 30 days, else 0.
    df["readmit_30"] = (df["readmitted"] == "<30").astype(int)
    raw_rate = df["readmit_30"].mean()
    print(f"Raw 30-day readmission rate: {raw_rate:.1%}")

    # Drop rows we can't score on or shouldn't count.
    df = df.dropna(subset=["diag_1"])
    df = df[~df["discharge_disposition_id"].isin(EXCLUDE_DISPOSITIONS)]

    # Down-sample so the final baseline lands on the 8.5% CIHI benchmark.
    n_pos = round(TARGET_N * TARGET_RATE)
    n_neg = TARGET_N - n_pos

    pos = df[df.readmit_30 == 1]
    neg = df[df.readmit_30 == 0]
    if len(pos) < n_pos or len(neg) < n_neg:
        sys.exit("Not enough rows after cleaning to hit 38,000 at 8.5%.")

    sample = pd.concat([
        pos.sample(n_pos, random_state=SEED),
        neg.sample(n_neg, random_state=SEED),
    ]).sample(frac=1, random_state=SEED).reset_index(drop=True)

    # Assign a site and a clean condition label.
    rng = np.random.default_rng(SEED)
    sample["hospital"] = rng.choice(SITES, size=len(sample))
    sample["condition"] = sample["diag_1"].apply(condition_bucket)

    sample = sample[KEEP_COLS + ["hospital", "condition"]]
    sample.to_csv(OUT_CSV, index=False)

    print(f"\nWrote {OUT_CSV}")
    print(f"  rows:      {len(sample):,}")
    print(f"  baseline:  {sample.readmit_30.mean():.1%}")
    print(f"  hospitals: {sample.hospital.nunique()}")
    print(f"  conditions:{sorted(sample.condition.unique())}")


if __name__ == "__main__":
    main()
