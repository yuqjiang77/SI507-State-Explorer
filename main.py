"""Command-line interface for the 2024 State Explorer."""

from explorer import INDICATORS, compare_states, load_states, lookup, rank_states

LABELS = {"population": "Population", "median_household_income": "Median household income",
          "poverty_rate": "Poverty rate"}


def display(field, value):
    """Format people, 2024 dollars or percentages."""
    if field == "poverty_rate":
        return f"{value:.1f}%"
    if field == "median_household_income":
        return f"${value:,}"
    return f"{value:,}"


def profile(state):
    """Print all three estimates for one state."""
    print(f"\n{state.state_name} ({state.state_code})")
    for field in INDICATORS:
        print(f"{LABELS[field]:<25} {display(field, getattr(state, field)):>14}")


def comparison(first, second):
    """Show both states and the signed difference."""
    gap = compare_states(first, second)
    print(f"\n{first.state_name} minus {second.state_name}")
    print(f"{'Indicator':<25}{first.state_code:>14}{second.state_code:>14}{'Difference':>16}")
    for field in INDICATORS:
        a = display(field, getattr(first, field))
        b = display(field, getattr(second, field))
        sign = '+' if gap[field] > 0 else '-' if gap[field] < 0 else ''
        difference = sign + display(field, abs(gap[field])).replace('%', ' pp')
        print(f"{LABELS[field]:<25}{a:>14}{b:>14}{difference:>16}")
    print("pp = percentage points")


def ranking(records):
    """Ask for an indicator and direction, then print all 50 positions."""
    choice = input("1 Population  2 Median household income  3 Poverty rate > ").strip()
    if choice not in ("1", "2", "3"):
        raise ValueError("Select 1, 2 or 3.")
    field = INDICATORS[int(choice) - 1]
    order = input("1 Highest first  2 Lowest first > ").strip()
    if order not in ("1", "2"):
        raise ValueError("Select 1 or 2.")
    ranked = rank_states(records, field, descending=(order == "1"))
    print(f"\n{LABELS[field]} ({'highest' if order == '1' else 'lowest'} first)")
    for position, state in enumerate(ranked, 1):
        value = display(field, getattr(state, field))
        print(f"{position:>2}. {state.state_code}  {state.state_name:<16} {value:>14}")


def main():
    """Load once and return to the menu after each operation."""
    records, index = load_states()
    print(f"2024 State Explorer | {len(records)} states | ACS 1-year estimates")
    while True:
        print("\n1 State profile    2 Compare states    3 Rank states    4 Exit")
        choice = input("Choose an option > ").strip()
        try:
            if choice == "1":
                profile(lookup(index, input("State code (e.g. MI) > ")))
            elif choice == "2":
                first = lookup(index, input("First state code > "))
                second = lookup(index, input("Second state code > "))
                comparison(first, second)
            elif choice == "3":
                ranking(records)
            elif choice == "4":
                return
            else:
                print("Select 1, 2, 3 or 4.")
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
