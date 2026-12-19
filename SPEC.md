# State Explorer specification

## 1. What the system does

The command-line program explores 2024 ACS 1-year estimates for the 50 U.S. states. A two-letter postal code returns a profile. Two codes return both profiles side by side and the first state's values minus the second's. Population differences are in people, income differences in 2024 dollars and poverty differences in percentage points.

For a ranking, the user selects an indicator and a direction. The program lists all 50 states in numerical order. Equal values keep their input order, alphabetical by state name in the supplied CSV. Position numbers label rows. Invalid choices and unknown codes return the user to the menu.

These are estimates for one year. The program cannot show trends or establish that a difference is statistically significant. It does not adjust incomes for state differences in living costs.

## 2. Data contract

The input ZIPs are state-level downloads from the U.S. Census Bureau's 2024 American Community Survey 1-year estimates. Each archive contains a table-specific `-Data.csv`. The first row gives field IDs and the second gives human-readable labels. Each table supplies `GEO_ID` and `NAME` plus the estimate below.

| Census table | Estimate field | Output and unit |
| --- | --- | --- |
| [B01003](https://data.census.gov/table/ACSDT1Y2024.B01003?g=010XX00US%240400000) | B01003_001E | population, people |
| [B19013](https://data.census.gov/table/ACSDT1Y2024.B19013?g=010XX00US%240400000) | B19013_001E | median_household_income, 2024 inflation-adjusted dollars |
| [S1701](https://data.census.gov/table/ACSST1Y2024.S1701?g=010XX00US%240400000) | S1701_C03_001E | poverty_rate, percent of people for whom poverty status is determined |

The preparation script requires one ZIP per table. It skips labels, maps the two-digit state FIPS suffix of each state GEO_ID to a postal code, and retains only the 50 states. This excludes DC and Puerto Rico. It joins estimates by code, checks that names agree and writes state_code, state_name and the three numeric fields to the CSV. The rate is already a percentage. No margins of error are imported.

Each state must appear once per table. Missing states, duplicate state codes, blank or nonnumeric estimates, negative values and rates above 100 cause an error. No values are imputed. The loader also checks the cleaned CSV for full code coverage and validates each StateRecord. It assumes the source names and codes describe the correct states.

## 3. Data structures and algorithms

The program builds a dictionary keyed by postal code for profiles and comparisons. It retains a list of the same records for ranking and a linear lookup baseline. Rejecting duplicate codes before insertion prevents silent overwrites.

For n states, assuming fixed-length codes and ordinary dictionary hashing, the expected costs are as follows.

| Operation | List plus dictionary | List alone |
| --- | --- | --- |
| Build from validated records | O(n) | O(n) |
| Profile | O(1) expected | O(n) worst case and average for uniform queries |
| Compare two states | O(1) expected | O(n) for two scans |
| Rank all states | O(n log n) | O(n log n) |
| Display the ranking | O(n) | O(n) |

The dictionary needs O(n) additional space. A lookup for Wyoming, last in the supplied list, examines 50 records with a linear scan. The dictionary looks up WY directly in expected constant time. Repeated queries benefit from the index, although the practical difference is small for 50 rows.

Ranking uses a stable merge sort. It splits the list in half, sorts each half, then merges by the selected numeric field. Taking the left record on ties preserves order. The merge uses O(n) auxiliary space overall and leaves the source list unchanged. A selection sort would take O(n²) comparisons and a typical swap-based version could reorder ties.

## 4. Falsification line

If a highest-first median household income ranking places a lower-income state before a higher-income state, the system fails its ranking specification.
