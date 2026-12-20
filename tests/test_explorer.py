"""Check the data contract, explorer operations and interactive menu."""

import csv

import pytest

from explorer import (DATA_FILE, INDICATORS, compare_states, linear_lookup,
                      load_states, lookup, rank_states)
from main import main
from models import StateRecord


def test_coverage_and_lookup():
    records, index = load_states()
    assert len(records) == len(index) == 50
    assert "DC" not in index and "PR" not in index
    assert lookup(index, " mi ") == StateRecord("MI", "Michigan", 10140459, 72389, 13.4)
    for state in records:
        assert linear_lookup(records, state.state_code.lower()) == lookup(index, state.state_code)


def test_unknown_state():
    records, index = load_states()
    with pytest.raises(ValueError):
        lookup(index, "DC")
    with pytest.raises(ValueError):
        linear_lookup(records, "ZZ")


def test_comparison_units_and_sign():
    _, index = load_states()
    assert compare_states(index["MI"], index["OH"]) == {
        "population": -1742845, "median_household_income": 177, "poverty_rate": 0.7
    }


def test_income_ranking():
    """A population sort, a text sort or a reversed sort gives a different order."""
    # Synthetic values make income order independent of population order.
    states = [StateRecord("MI", "Michigan", 300, 98000, 12.0),
              StateRecord("OH", "Ohio", 100, 103000, 10.0),
              StateRecord("CA", "California", 200, 72000, 11.0)]
    result = rank_states(states, "median_household_income", descending=True)
    assert [s.state_code for s in result] == ["OH", "MI", "CA"]


@pytest.mark.parametrize("field", INDICATORS)
@pytest.mark.parametrize("descending", [True, False])
def test_all_rankings(field, descending):
    records, _ = load_states()
    original = records.copy()
    expected = sorted(records, key=lambda s: getattr(s, field), reverse=descending)
    assert rank_states(records, field, descending) == expected
    assert records == original


def test_equal_rates_keep_both_states():
    _, index = load_states()
    states = [index["TX"], index["NH"], index["MI"]]
    assert rank_states(states, "poverty_rate") == [index["TX"], index["MI"], index["NH"]]


@pytest.mark.parametrize("value", [-1, 101, float("nan")])
def test_invalid_rate(value):
    with pytest.raises(ValueError):
        StateRecord("MI", "Michigan", 1, 1, value)


@pytest.mark.parametrize("problem", ["duplicate", "missing", "blank_income"])
def test_invalid_csv(tmp_path, problem):
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    if problem == "duplicate":
        rows.append(rows[1])
    elif problem == "missing":
        rows.pop()
    else:
        rows[1][3] = ""
    path = tmp_path / "invalid.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(rows)
    with pytest.raises(ValueError):
        load_states(path)


def test_menu_recovers_and_runs_all_options(monkeypatch, capsys):
    answers = iter(["1", "ZZ", "1", "MI", "2", "MI", "OH", "3", "2", "1", "4"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    main()
    output = capsys.readouterr().out
    assert "two-letter" in output and "Michigan (MI)" in output
    assert "+0.7 pp" in output
    assert "1. MA  Massachusetts" in output and "50. MS  Mississippi" in output
