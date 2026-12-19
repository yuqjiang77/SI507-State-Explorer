"""Build data/states_2024.csv from the three Census 2024 ACS 1-year ZIPs."""

import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

DATA = Path(__file__).resolve().parent / "data"
RAW = DATA / "raw"
OUTPUT = DATA / "states_2024.csv"

# State FIPS codes retain leading zeros. DC and Puerto Rico are outside this list.
FIPS = dict(pair.split(":") for pair in """
01:AL 02:AK 04:AZ 05:AR 06:CA 08:CO 09:CT 10:DE 12:FL 13:GA
15:HI 16:ID 17:IL 18:IN 19:IA 20:KS 21:KY 22:LA 23:ME 24:MD
25:MA 26:MI 27:MN 28:MS 29:MO 30:MT 31:NE 32:NV 33:NH 34:NJ
35:NM 36:NY 37:NC 38:ND 39:OH 40:OK 41:OR 42:PA 44:RI 45:SC
46:SD 47:TN 48:TX 49:UT 50:VT 51:VA 53:WA 54:WV 55:WI 56:WY
""".split())


def read_table(table, field, convert):
    """Read one estimate per state and reject duplicates or missing estimates."""
    files = list(RAW.glob(table + "*.zip"))
    if len(files) != 1:
        raise ValueError(f"Expected one {table} ZIP in {RAW}, found {len(files)}")
    records = {}
    with ZipFile(files[0]) as archive:
        with archive.open(table + "-Data.csv") as stream:
            reader = csv.DictReader(TextIOWrapper(stream, encoding="utf-8-sig"))
            for row in reader:
                geo = row["GEO_ID"]
                if geo == "Geography":  # Census includes a second row of labels.
                    continue
                if not geo.startswith("0400000US") or geo[9:] not in FIPS:
                    continue
                code = FIPS[geo[9:]]
                if code in records:
                    raise ValueError(f"Duplicate state in {table}: {code}")
                value = convert(row[field])
                if not value >= 0 or (field == "S1701_C03_001E" and value > 100):
                    raise ValueError(f"Invalid {field} for {code}: {value}")
                records[code] = (row["NAME"].strip(), value)
    missing = set(FIPS.values()) - records.keys()
    if missing:
        raise ValueError(f"Missing states in {table}: {sorted(missing)}")
    return records


def main():
    """Join the tables by state code and save one row per state."""
    population = read_table("ACSDT1Y2024.B01003", "B01003_001E", int)
    income = read_table("ACSDT1Y2024.B19013", "B19013_001E", int)
    poverty = read_table("ACSST1Y2024.S1701", "S1701_C03_001E", float)
    rows = []
    for code in population:
        name, people = population[code]
        if not name or name != income[code][0] or name != poverty[code][0]:
            raise ValueError(f"Inconsistent state name for {code}")
        rows.append((code, name, people, income[code][1], poverty[code][1]))
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["state_code", "state_name", "population",
                         "median_household_income", "poverty_rate"])
        writer.writerows(sorted(rows, key=lambda row: row[1]))
    print(f"Saved {len(rows)} states to {OUTPUT}")


if __name__ == "__main__":
    main()
