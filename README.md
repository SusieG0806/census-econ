# census-econ

`census-econ` is a user-friendly Python client for the U.S. Census Bureau Economic Indicators Time Series API.

The package focuses on making Census economic indicator data easier to retrieve, interpret, and analyze in pandas. In addition to downloading data from the API, `census-econ` converts code-oriented Census fields into more readable labels, standardizes common columns, parses dates and numeric values, and provides convenience functions for commonly used economic datasets.

## Why census-econ?

General-purpose Census API packages already exist. In particular, [`censusdis`](https://pypi.org/project/censusdis/) provides broad access to Census datasets and can download Census API results into pandas DataFrames.

`census-econ` has a narrower goal: it focuses specifically on the U.S. Census Bureau Economic Indicators Time Series API and adds an economic-data-oriented layer on top of the raw API structure.

In particular, the package aims to:

- replace Census code-oriented fields and values with readable labels where possible;
- preserve the original Census codes for reference;
- standardize common columns across Economic Indicators datasets;
- parse monthly time fields into pandas datetime values;
- convert numeric values to appropriate numeric types;
- convert Census `yes` / `no` fields into boolean values;
- provide convenience functions for commonly used economic indicators;
- validate and standardize common query inputs;
- provide consistent API error handling and retry behavior; and
- return tidy pandas DataFrames that are easier to use directly in analysis.

The goal is therefore not simply to reproduce the generic Census download functionality available in packages such as `censusdis`, but to make Economic Indicators datasets easier to discover, interpret, and analyze.

## Supported datasets

The current version includes convenience functions for three Census Economic Indicators datasets:

### New Residential Construction

Dataset code: `resconst`

Convenience function:

```python
client.get_residential_construction()
```

The cleaned output includes readable housing categories such as:

- Housing starts
- Annualized housing starts
- Building permits
- Housing completions
- Housing units under construction
- Authorized but not started

### Advance Monthly Retail Sales

Dataset code: `marts`

Convenience function:

```python
client.get_retail_sales()
```

The cleaned output includes readable retail categories and data-type labels such as:

- Building material and garden equipment and supplies dealers
- Food and beverage stores
- Motor vehicle and parts dealers
- Sales - Monthly
- Month-to-month percent change in sales

### Business Formation Statistics

Dataset code: `bfs`

Convenience function:

```python
client.get_business_formations()
```

The cleaned output includes readable labels such as:

- Business Applications
- High-Propensity Business Applications
- Business Applications with Planned Wages
- Projected Business Formations within 4 Quarters
- Projected Business Formations within 8 Quarters

## Installation

Install the package with:

```bash
pip install census-econ
```

For local development with `uv`:

```bash
git clone <repository-url>
cd census-econ
uv sync
```

## Census API key

A U.S. Census Bureau API key is required.

Create an environment variable named `CENSUS_API_KEY`:

```bash
export CENSUS_API_KEY="your-api-key"
```

Do not store API keys directly in source code or commit them to GitHub.

You may also pass the key directly when creating the client:

```python
from census_econ import CensusEconClient

client = CensusEconClient(
    api_key="your-api-key"
)
```

Using an environment variable is recommended.

### Getting a Census API key

A free Census API key can be requested from the U.S. Census Bureau API key signup page:

https://api.census.gov/data/key_signup.html

After receiving the key, follow the activation instructions in the Census email before using it.

## Quick start

```python
from census_econ import CensusEconClient

client = CensusEconClient()

df = client.get_residential_construction(
    time_period="2025-01"
)

print(df.head())
```

The returned DataFrame contains cleaned columns such as:

```text
value
data_type
time_slot_id
is_error
category
seasonally_adjusted
date
data_type_label
category_label
```

The original Census codes are preserved while readable labels are added.

For example:

```text
category = ASTARTS
category_label = Annualized housing starts
```

## Retail sales example

```python
from census_econ import CensusEconClient

client = CensusEconClient()

retail = client.get_retail_sales(
    time_period="2025-01"
)

print(
    retail[
        [
            "category",
            "category_label",
            "data_type",
            "data_type_label",
            "value",
        ]
    ].head()
)
```

A raw Census value such as:

```text
category = 444
```

is supplemented with a readable label such as:

```text
category_label =
Building material and garden equipment and supplies dealers
```

## Business formation example

```python
from census_econ import CensusEconClient

client = CensusEconClient()

bfs = client.get_business_formations(
    time_period="2025-01"
)

print(
    bfs[
        [
            "data_type",
            "data_type_label",
            "value",
            "date",
            "geography_label",
        ]
    ].head()
)
```

For example:

```text
BA_HBA
```

is supplemented with:

```text
High-Propensity Business Applications
```

## Raw versus cleaned output

Convenience functions return cleaned data by default.

```python
clean = client.get_residential_construction(
    time_period="2025-01"
)
```

To retrieve the original Census API fields instead:

```python
raw = client.get_residential_construction(
    time_period="2025-01",
    clean=False,
)
```

The same pattern works for retail sales and business formation data.

## Generic API access

Users can also query supported Economic Indicators datasets directly:

```python
df = client.get(
    dataset="resconst",
    variables=[
        "cell_value",
        "data_type_code",
        "category_code",
        "seasonally_adj",
        "error_data",
    ],
    time_period="2025-01",
)
```

For datasets that require a geography predicate:

```python
df = client.get(
    dataset="bfs",
    variables=[
        "cell_value",
        "data_type_code",
        "category_code",
        "seasonally_adj",
    ],
    time_period="2025-01",
    geography="us:*",
)
```

## Error handling

`census-econ` defines a package-specific exception:

```python
from census_econ import CensusEconError
```

The client handles several common API problems, including:

- missing API keys;
- request timeouts;
- Census API rate limits;
- temporary server errors;
- HTTP request failures; and
- non-JSON responses.

Temporary rate-limit and server failures are retried automatically.

## Pagination

The supported Census Economic Indicators Time Series endpoints do not expose a documented page-number, page-size, or continuation-token pagination interface.

For time-series retrieval, users can request a complete period directly with Census time expressions such as:

```text
from 2024-01 to 2025-01

## Testing

The test suite uses mocked API responses and local DataFrames, so tests do not require internet access or a real Census API key.

Run the tests with:

```bash
uv run pytest -v
```

The current test suite covers:

- missing API keys;
- successful API response parsing;
- HTTP errors;
- residential construction cleaning;
- retail sales cleaning;
- business formation cleaning;
- readable code labels;
- numeric conversion;
- date parsing;
- boolean conversion; and
- preservation of unknown codes.

## Package structure

```text
census-econ/
├── src/
│   └── census_econ/
│       ├── __init__.py
│       ├── client.py
│       └── cleaning.py
├── tests/
│   ├── test_client.py
│   └── test_cleaning.py
├── README.md
├── pyproject.toml
└── uv.lock
```

## Data source

The package uses the U.S. Census Bureau Economic Indicators Time Series API:

```text
https://api.census.gov/data/timeseries/eits/
```

Relevant Census datasets include:

- `resconst` — New Residential Construction
- `marts` — Advance Monthly Retail Sales
- `bfs` — Business Formation Statistics

## Development

Install dependencies:

```bash
uv sync
```

Run tests:

```bash
uv run pytest -v
```

Run Python in the project environment:

```bash
uv run python
```

## Documentation

Full package documentation will be available through Read the Docs.

Documentation will include:

- installation instructions;
- API reference;
- dataset-specific examples;
- error-handling guidance; and
- a worked economic-data vignette.

## License

This project is distributed under the MIT License.

## Author

Yixin Gou

Columbia University  
QMSS G5072 Modern Data Structures