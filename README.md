# census-econ

`census-econ` is a small Python client for the U.S. Census Bureau Economic Indicators Time Series (EITS) API.

The package provides a convenient interface for downloading selected Census economic indicator datasets and returning them as tidy pandas DataFrames. In addition to a generic API interface, it includes dataset-specific convenience methods and cleaning functions that convert raw Census codes into more readable labels and standardized columns.

## Links

- TestPyPI: https://test.pypi.org/project/census-econ/
- Documentation: https://census-econ-yixin.readthedocs.io/
- Source code: https://github.com/SusieG0806/census-econ

## Why this package?

The Census Bureau provides many economic datasets through public APIs, but raw API responses often contain coded values, inconsistent field names, and string-formatted numeric or date values.

`census-econ` is designed specifically for several Economic Indicators Time Series datasets. It provides:

- a small Python interface to the Census EITS API;
- convenience methods for commonly used datasets;
- standardized DataFrame output;
- readable labels for Census codes;
- numeric, datetime, and boolean type conversion;
- preservation of original Census codes;
- API-key handling through environment variables;
- retries for rate limiting, server errors, and timeouts;
- explicit error messages through `CensusEconError`;
- offline unit tests using mocked API responses.

## Relationship to `censusdis`

The Python ecosystem already includes [`censusdis`](https://github.com/vengroff/censusdis), a more general package for discovering and downloading Census datasets.

`census-econ` does not attempt to replace `censusdis`.

Instead, this project focuses specifically on the Census Bureau Economic Indicators Time Series API and provides a more specialized interface for selected EITS datasets.

Its main added value is:

- dataset-specific convenience functions;
- human-readable labels instead of only raw Census codes;
- standardized column names across supported datasets;
- automatic conversion of dates, numeric values, and yes/no fields;
- cleaning functions tailored to the structure of EITS responses.

For users who need broad access to many Census datasets, `censusdis` may be a better general-purpose choice. For users working specifically with the supported EITS datasets, `census-econ` provides a smaller and more opinionated interface.

## Supported datasets

The package currently includes convenience methods and cleaning functions for three Census EITS datasets:

| Dataset | Census code | Convenience method |
|---|---|---|
| Residential Construction | `resconst` | `get_residential_construction()` |
| Monthly Retail Trade Survey | `marts` | `get_retail_sales()` |
| Business Formation Statistics | `bfs` | `get_business_formations()` |

The generic `get()` method can also be used to make other EITS API requests.

## Installation

### Install from TestPyPI

Version `0.1.0` is published on TestPyPI.

Because TestPyPI is a testing package index and may not contain all dependencies, first install the package dependencies from the normal Python package index:

```bash
python -m pip install pandas requests
```

Then install `census-econ` from TestPyPI without resolving dependencies there:

```bash
python -m pip install \
  --index-url https://test.pypi.org/simple/ \
  --no-deps \
  census-econ==0.1.0
```

Verify the installation:

```bash
python -c "import census_econ; print(census_econ.__version__)"
```

Expected output:

```text
0.1.0
```

### Install from source

Clone the public repository:

```bash
git clone https://github.com/SusieG0806/census-econ.git
cd census-econ
```

If `uv` is installed:

```bash
uv sync
```

To include development dependencies:

```bash
uv sync --group dev
```

## Census API key

A Census API key is recommended for making requests to the Census API.

The package looks for the key in the environment variable:

```text
CENSUS_API_KEY
```

For example, on macOS or Linux:

```bash
export CENSUS_API_KEY="your-api-key"
```

Do not commit a real API key to Git or place it directly in source code.

You may also pass a key directly when creating the client:

```python
from census_econ import CensusEconClient

client = CensusEconClient(api_key="your-api-key")
```

Using an environment variable is recommended.

### Getting a Census API key

A Census API key can be requested from the U.S. Census Bureau API key signup page:

https://api.census.gov/data/key_signup.html

After receiving the key, store it in the `CENSUS_API_KEY` environment variable before running examples that make live API requests.

## Quick start

Create a client:

```python
from census_econ import CensusEconClient

client = CensusEconClient()
```

If `CENSUS_API_KEY` is defined in the environment, the client will use it automatically.

## Residential Construction

Download Residential Construction data:

```python
housing = client.get_residential_construction(
    time_period="2024-01"
)

print(housing.head())
```

By default, `clean=True`, so the result is returned as a cleaned DataFrame.

The cleaning step:

- renames important fields to consistent names;
- converts `cell_value` to numeric values;
- converts time fields to pandas datetime values;
- converts known Census codes into readable labels;
- preserves the original codes.

To return the raw API response as a DataFrame:

```python
housing_raw = client.get_residential_construction(
    time_period="2024-01",
    clean=False,
)
```

## Monthly Retail Trade Survey

Download Monthly Retail Trade Survey data:

```python
retail = client.get_retail_sales(
    time_period="2024-01"
)

print(retail.head())
```

A time range can also be requested:

```python
retail = client.get_retail_sales(
    time_period="from 2024-01 to 2025-01"
)
```

The cleaned output includes readable labels for fields such as data type and category while retaining the original Census codes.

Example filtering:

```python
filtered = retail[
    (retail["category_code"] == "444")
    & (retail["data_type_code"] == "SM")
    & (retail["seasonally_adjusted"] == True)
]

print(filtered)
```

## Business Formation Statistics

Download Business Formation Statistics for the United States:

```python
bfs = client.get_business_formations(
    time_period="2024-01"
)

print(bfs.head())
```

The default geography is:

```text
us:*
```

It can also be supplied explicitly:

```python
bfs = client.get_business_formations(
    time_period="2024-01",
    geography="us:*",
)
```

For cleaned national data, the package converts the raw `us` field into a standardized geography code and adds a readable geography label.

## Generic API interface

The package also provides a generic `get()` method for users who want direct control over an EITS request.

Example:

```python
df = client.get(
    dataset="marts",
    variables=["cell_value", "time_slot_id"],
    time_period="2024-01",
)

print(df.head())
```

A geography can optionally be supplied:

```python
df = client.get(
    dataset="bfs",
    variables=["cell_value", "time_slot_id"],
    time_period="2024-01",
    geography="us:*",
)
```

The generic method returns the API response as a pandas DataFrame without applying dataset-specific cleaning.

## Raw versus cleaned data

Each dataset-specific convenience method accepts a `clean` argument.

For example:

```python
clean_df = client.get_retail_sales(
    time_period="2024-01",
    clean=True,
)

raw_df = client.get_retail_sales(
    time_period="2024-01",
    clean=False,
)
```

Using `clean=True` applies the corresponding cleaning function:

```python
from census_econ import (
    clean_resconst,
    clean_marts,
    clean_bfs,
)
```

The cleaning functions can also be called directly on compatible DataFrames.

## Data cleaning

The package follows several general cleaning principles.

### Readable labels

Raw Census codes are converted into readable labels when mappings are known.

The original codes are retained in separate columns so that no information is lost.

### Numeric conversion

Values returned by the API as strings are converted to numeric types when appropriate.

For example:

```text
"12345"
```

becomes a numeric value rather than remaining a string.

### Date conversion

Time variables are converted to pandas datetime values where appropriate, making filtering and time-series analysis easier.

### Boolean conversion

Yes/no variables are converted to pandas nullable boolean values when applicable.

### Unknown codes

Unknown or newly introduced Census codes are preserved rather than causing the cleaning step to fail.

This makes the package more robust to changes in Census API responses.

## Error handling

API-related failures are wrapped in:

```python
CensusEconError
```

Example:

```python
from census_econ import CensusEconClient, CensusEconError

client = CensusEconClient()

try:
    data = client.get_retail_sales(
        time_period="2024-01"
    )
except CensusEconError as exc:
    print(f"Census API request failed: {exc}")
```

The client handles several common failure conditions.

### Rate limiting

HTTP `429 Too Many Requests` responses are retried.

When the Census API supplies a `Retry-After` header, the client uses it before retrying.

### Server errors

Temporary `5xx` server errors are retried using exponential backoff.

### Timeouts

Request timeouts are retried before a final `CensusEconError` is raised.

### Invalid responses

HTTP request failures and invalid JSON responses are converted into descriptive `CensusEconError` exceptions.

## Pagination

The Census Economic Indicators Time Series API does not currently document a conventional pagination system based on page numbers, page sizes, offsets, or continuation tokens for these requests.

For the supported EITS datasets, larger time ranges are requested directly through the API's time expressions.

For example:

```python
retail = client.get_retail_sales(
    time_period="from 2024-01 to 2025-01"
)
```

Therefore, `census-econ` does not implement artificial page-by-page pagination for these endpoints.

If the upstream API introduces a documented pagination mechanism in the future, pagination support can be added to the client.

## Testing

The project uses `pytest`.

Install development dependencies:

```bash
uv sync --group dev
```

Run the test suite:

```bash
uv run pytest
```

The tests use mocked HTTP responses and do not require a real Census API key or live network access.

The test suite covers areas including:

- generic API requests;
- convenience methods;
- data cleaning;
- unknown Census codes;
- rate-limit retries;
- timeout retries;
- error handling.

## Example vignette

A Jupyter notebook demonstrating the package is available at:

```text
examples/vignette.ipynb
```

The vignette demonstrates:

- setting up the client;
- downloading Residential Construction data;
- downloading Monthly Retail Trade Survey data;
- downloading Business Formation Statistics data;
- requesting a multi-month time range;
- filtering cleaned retail data;
- plotting a retail time series.

To run the notebook locally:

```bash
uv sync --group dev
uv run jupyter notebook examples/vignette.ipynb
```

A Census API key is required for cells that make live API requests.

## Documentation

The documentation is built with Sphinx and hosted on Read the Docs:

https://census-econ-yixin.readthedocs.io/

To build the documentation locally:

```bash
uv sync --group docs
uv run sphinx-build -W -b html docs docs/_build/html
```

The generated HTML documentation will be located in:

```text
docs/_build/html
```

## Project structure

```text
census-econ/
├── .gitignore
├── .readthedocs.yaml
├── LICENSE
├── README.md
├── pyproject.toml
├── uv.lock
├── docs/
│   ├── api.rst
│   ├── conf.py
│   ├── index.rst
│   ├── installation.rst
│   └── usage.rst
├── examples/
│   └── vignette.ipynb
├── src/
│   └── census_econ/
│       ├── __init__.py
│       ├── cleaning.py
│       └── client.py
└── tests/
    ├── test_cleaning.py
    └── test_client.py
```

## Public package

The package is published on TestPyPI as version `0.1.0`:

https://test.pypi.org/project/census-econ/

Example installation:

```bash
python -m pip install pandas requests

python -m pip install \
  --index-url https://test.pypi.org/simple/ \
  --no-deps \
  census-econ==0.1.0
```

## License

This project is released under the MIT License.

See the `LICENSE` file for details.

## Author

Yixin Gou