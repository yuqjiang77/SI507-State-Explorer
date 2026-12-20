## Session 1 — 2026-12-17

## What I asked the model to do
Help me plan the data source and schema for the project. Specifically, identify 2024 ACS 1-year state-level indicators for population, median household income, and poverty rate, confirm the field meanings and units, and suggest how to merge the files by state code.
## What I kept
- The three core indicators: total population, median household income, and poverty rate.
- The requirement to use the same year (2024 ACS 1-year estimates) for all indicators.
- The plan to merge by a normalized two-letter state postal code.
- The decision to exclude D.C., Puerto Rico, and aggregate/U.S. total rows so that the final dataset contains exactly 50 states.
## What I changed and why
- I decided to exclude D.C., Puerto Rico, and aggregate/U.S. total rows so that the final dataset contains exactly 50 states. 
- I decided to inspect several rows manually before writing `prepare_data.py`, because the merge keys and exclusion rules had to be verified against the real files.


## Session 2 — 2026-12-17

## What I asked the model to do
Implement the three core functions in `explorer.py`: single-state query, two-state comparison, and indicator ranking. For comparison, differences should be population in people, income in 2024 dollars, and poverty rate in percentage points. For ranking, the user selects an indicator and direction, the program lists all 50 states in numerical order, ties keep the input order (alphabetical by state name in the CSV), and row position numbers are labels only.
## What I kept
- The three core functions and their separation from the CLI.
- The comparison output showing both state profiles side by side plus the first state's values minus the second state's values.
- The ranking behavior: sort by the selected indicator and direction, preserve all 50 states, and number rows by position.
## What I changed and why
- I verified and adjusted the tie behavior so that equal values keep the CSV's alphabetical input order. This relies on Python's stable sort; I made sure the input order is established at load time.
- I made invalid state codes and invalid ranking choices return a controlled error/message rather than raising an unhandled exception.


## Session 3 — 2026-12-19

## What I asked the model to do
Write a pytest suite covering the core functionality and the ranking algorithm: single-state query correctness, consistency between dictionary lookup and list lookup, two-state comparison differences, ranking direction with no lost or duplicated records, invalid state codes/missing values, and at least one falsification-style test that would catch a broken ranking implementation.
## What I kept
- Tests using a small known fixture dataset with known correct order, so ranking tests do not depend on live downloads.
- Tests for:
  - single-state query returning the correct record,
  - dictionary lookup matching list lookup,
  - comparison differences,
  - ranking direction and completeness (50 states, no duplicates/losses),
  - invalid input handling.
- A falsification test based on the spec condition: in descending order, if a previous state's value is smaller than the next state's value, the ranking requirement is violated.
## What I changed and why
- I made the ranking test check both monotonicity and preservation of all rows, not just the first/last element, to avoid a weak test that passes on partially broken output.
- I added fixture-based tests for tie handling so stable input order is verified independently of the real CSV.


## Session 4 — 2026-12-19

## What I asked the model to do
Improve `README.md`. Generate a final verification checklist based on the deliverables and help me check whether anything was missing before submission: seven repository items, pytest passing, interface starting, `SPEC.md` matching code, `AI_LOG.md` complete, and a fresh-folder clone test.

## What I kept
- The checklist of required deliverables

## What I changed and why
- I cloned the repository into a new empty folder, followed `README.md`, prepared/loaded the data, ran `pytest`, and started the CLI to test single-state query, comparison, and ranking.
- Updated `README.md`
