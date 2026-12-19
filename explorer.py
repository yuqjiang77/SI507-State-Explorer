"""Load, look up, compare and rank U.S. states."""

import csv
from pathlib import Path

from models import StateRecord
from prepare_data import FIPS

DATA_FILE = Path(__file__).resolve().parent / "data" / "states_2024.csv"
STATE_CODES = set(FIPS.values())


def load_states(path=DATA_FILE):
    """Return (records, by_code) with one shared StateRecord per U.S. state.

    Reject missing fields, invalid estimates, unexpected codes, duplicate
    codes and incomplete coverage instead of silently dropping states.
    """
    records = []
    by_code = {}
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                state = StateRecord(
                    state_code=row["state_code"].strip().upper(),
                    state_name=row["state_name"].strip(),
                    population=int(row["population"]),
                    median_household_income=int(row["median_household_income"]),
                    poverty_rate=float(row["poverty_rate"]),
                )
            except (KeyError, AttributeError, TypeError, ValueError) as error:
                raise ValueError(f"Invalid data on CSV line {reader.line_num}: {error}") from error

            code = state.state_code
            if code not in STATE_CODES:
                raise ValueError(f"Unknown state code: {code}")
            if code in by_code:
                raise ValueError(f"Duplicate state code: {code}")
            records.append(state)
            by_code[code] = state

    missing = STATE_CODES - by_code.keys()
    if missing:
        raise ValueError("Missing states: " + ", ".join(sorted(missing)))
    return records, by_code


INDICATORS = ("population", "median_household_income", "poverty_rate")


def lookup(by_code, code):
    """Find a state in the dictionary, ignoring case and surrounding spaces."""
    key = code.strip().upper()
    if key not in by_code:
        raise ValueError("Enter a two-letter U.S. state code such as MI.")
    return by_code[key]


def linear_lookup(records, code):
    """Scan the list for the same result as lookup, for comparison."""
    key = code.strip().upper()
    for state in records:
        if state.state_code == key:
            return state
    raise ValueError("Enter a two-letter U.S. state code such as MI.")


def compare_states(first, second):
    """Return first minus second, with the rate difference in percentage points."""
    return {
        "population": first.population - second.population,
        "median_household_income": first.median_household_income - second.median_household_income,
        "poverty_rate": round(first.poverty_rate - second.poverty_rate, 1),
    }


def rank_states(records, indicator, descending=True):
    """Merge sort by numeric value, preserving input order for ties."""
    if indicator not in INDICATORS:
        raise ValueError("Unknown indicator.")
    if len(records) <= 1:
        return records[:]

    middle = len(records) // 2
    left = rank_states(records[:middle], indicator, descending)
    right = rank_states(records[middle:], indicator, descending)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        a = getattr(left[i], indicator)
        b = getattr(right[j], indicator)
        # Choose the left record on a tie to keep the original order.
        take_left = a >= b if descending else a <= b
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
