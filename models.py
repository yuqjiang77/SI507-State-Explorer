"""Represent one state's 2024 American Community Survey estimates."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StateRecord:
    """Store one state's indicators.

    Invariants: the code is two uppercase ASCII letters and the name is
    nonblank. Population and median household income (2024 dollars) are
    nonnegative integers. Poverty rate is a percentage from 0 to 100.
    A frozen record cannot be changed through ordinary field assignment.
    """

    state_code: str
    state_name: str
    population: int
    median_household_income: int
    poverty_rate: float

    def __post_init__(self):
        """Check the invariants when a record is created."""
        code = self.state_code
        if not (isinstance(code, str) and len(code) == 2 and code.isascii()
                and code.isalpha() and code.isupper()):
            raise ValueError("State code must be two uppercase letters.")
        if not isinstance(self.state_name, str) or not self.state_name.strip():
            raise ValueError("State name cannot be blank.")
        if type(self.population) is not int or self.population < 0:
            raise ValueError("Population must be a nonnegative integer.")
        income = self.median_household_income
        if type(income) is not int or income < 0:
            raise ValueError("Median household income must be a nonnegative integer.")
        if type(self.poverty_rate) not in (int, float) or not 0 <= self.poverty_rate <= 100:
            raise ValueError("Poverty rate must be between 0 and 100.")
