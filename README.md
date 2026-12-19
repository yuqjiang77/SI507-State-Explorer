# SI507 State Explorer

Explore 2024 American Community Survey (ACS) estimates for the 50 U.S. states. Look up a state, compare two states, or rank all 50 by population, median household income or poverty rate.

## Run from a fresh clone

Use Python 3.9 or later. The application uses the standard library. Only the tests need pytest. Run these commands in a terminal with Git and Python available. If you already have the project open, start at the pip command in the folder containing main.py.

```sh
git clone https://github.com/yuqjiang77/SI507-State-Explorer.git
cd SI507-State-Explorer
python -m pip install -r requirements.txt
python prepare_data.py
python -m pytest -q
python main.py
```

On Windows, use `py` in place of `python` if needed. On macOS or Linux you may need `python3`.

The clone includes the three original Census ZIP files in `data/raw/` and the cleaned `data/states_2024.csv`. The preparation command rebuilds the CSV offline and should report 50 states. Keep the raw ZIPs compressed. You can also launch the app directly with the included CSV.

## Try the menu

Press Enter after each input.

| Option | Example inputs in order | Result |
| --- | --- | --- |
| 1. State profile | 1, MI | Michigan's population, median household income and poverty rate |
| 2. Compare states | 2, MI, OH | Michigan minus Ohio, including a poverty rate difference of +0.7 percentage points |
| 3. Rank states | 3, 2, 1 | Median household income, highest first. Massachusetts leads at $104,828. |
| 4. Exit | 4 | Close the program |

State codes are case-insensitive. Rankings list every state and preserve the CSV order for ties. Use the terminal scroll bar to see the top of a long ranking.

## Reproduce the income check

```sh
python -m pytest -v tests/test_explorer.py::test_income_ranking
```

The test uses three synthetic records with different population and income orders. See [SPEC.md](SPEC.md) for the source tables, algorithms and limitations.
