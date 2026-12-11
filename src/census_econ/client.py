import os
import time

import pandas as pd
import requests

from .cleaning import clean_bfs, clean_marts, clean_resconst


BASE_URL = "https://api.census.gov/data/timeseries/eits"


class CensusEconError(Exception):
    """Base exception for census-econ."""

    pass


class CensusEconClient:
    """
    Client for the U.S. Census Bureau Economic Indicators Time Series API.

    Parameters
    ----------
    api_key : str, optional
        Census API key. If not provided, the client reads
        the CENSUS_API_KEY environment variable.
    timeout : int or float, default 30
        Maximum number of seconds to wait for an API response.
    max_retries : int, default 3
        Maximum number of attempts for temporary API failures.
    """

    def __init__(
        self,
        api_key=None,
        timeout=30,
        max_retries=3,
    ):
        self.api_key = api_key or os.getenv("CENSUS_API_KEY")

        if not self.api_key:
            raise CensusEconError(
                "No Census API key found. "
                "Pass api_key=... or set the "
                "CENSUS_API_KEY environment variable."
            )

        self.timeout = timeout
        self.max_retries = max_retries

    def _request(
        self,
        dataset,
        variables,
        time_period,
        geography=None,
    ):
        """
        Send a request to a Census EITS dataset.

        Parameters
        ----------
        dataset : str
            EITS dataset abbreviation, such as ``marts``,
            ``resconst``, or ``bfs``.
        variables : list of str
            Census variables to request.
        time_period : str
            Census time expression, such as ``2025-01``
            or ``from 2024-01 to 2025-12``.
        geography : str, optional
            Census API geography expression, such as ``us:*``.

        Returns
        -------
        list
            Parsed JSON response.
        """
        url = f"{BASE_URL}/{dataset}"

        params = {
            "get": ",".join(variables),
            "time": time_period,
            "key": self.api_key,
        }

        if geography is not None:
            params["for"] = geography

        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    url,
                    params=params,
                    timeout=self.timeout,
                )

                if response.status_code == 429:
                    if attempt == self.max_retries - 1:
                        raise CensusEconError(
                            "Census API rate limit exceeded."
                        )

                    retry_after = response.headers.get(
                        "Retry-After",
                        "1",
                    )

                    try:
                        wait = float(retry_after)
                    except ValueError:
                        wait = 1.0

                    time.sleep(wait)
                    continue

                if 500 <= response.status_code < 600:
                    if attempt == self.max_retries - 1:
                        raise CensusEconError(
                            "Census API returned a server error "
                            f"({response.status_code})."
                        )

                    time.sleep(2 ** attempt)
                    continue

                response.raise_for_status()

                try:
                    return response.json()
                except requests.exceptions.JSONDecodeError as exc:
                    preview = response.text[:500]

                    raise CensusEconError(
                        "Census API returned a non-JSON response. "
                        f"Status code: {response.status_code}. "
                        f"Response preview: {preview!r}"
                    ) from exc

            except requests.Timeout as exc:
                if attempt == self.max_retries - 1:
                    raise CensusEconError(
                        "The Census API request timed out."
                    ) from exc

                time.sleep(2 ** attempt)

            except requests.RequestException as exc:
                raise CensusEconError(
                    f"Census API request failed: {exc}"
                ) from exc

        raise CensusEconError(
            "Census API request failed after multiple attempts."
        )

    def get(
        self,
        dataset,
        variables,
        time_period,
        geography=None,
    ):
        """
        Retrieve Census Economic Indicators data as a pandas DataFrame.

        Parameters
        ----------
        dataset : str
            EITS dataset abbreviation.
        variables : list of str
            Variables to request.
        time_period : str
            Census time expression.
        geography : str, optional
            Census API geography expression, such as ``us:*``.

        Returns
        -------
        pandas.DataFrame
            API results with the first JSON row used as column names.
        """
        data = self._request(
            dataset=dataset,
            variables=variables,
            time_period=time_period,
            geography=geography,
        )

        if not data or len(data) < 2:
            return pd.DataFrame()

        columns = data[0]
        rows = data[1:]

        return pd.DataFrame(
            rows,
            columns=columns,
        )

    def get_residential_construction(
        self,
        time_period,
        clean=True,
    ):
        """
        Retrieve New Residential Construction data.

        Parameters
        ----------
        time_period : str
            Census time expression, such as ``2025-01``
            or ``from 2024-01 to 2025-12``.
        clean : bool, default True
            If True, return a cleaned DataFrame with readable labels
            and parsed data types. If False, return the raw API data.

        Returns
        -------
        pandas.DataFrame
            Residential construction data.
        """
        variables = [
            "cell_value",
            "data_type_code",
            "time_slot_id",
            "error_data",
            "category_code",
            "seasonally_adj",
        ]

        df = self.get(
            dataset="resconst",
            variables=variables,
            time_period=time_period,
        )

        if clean:
            return clean_resconst(df)

        return df

    def get_retail_sales(
        self,
        time_period,
        clean=True,
    ):
        """
        Retrieve Advance Monthly Retail Sales data.

        Parameters
        ----------
        time_period : str
            Census time expression, such as ``2025-01``
            or ``from 2024-01 to 2025-12``.
        clean : bool, default True
            If True, return cleaned data with readable columns
            and parsed data types. If False, return raw API data.

        Returns
        -------
        pandas.DataFrame
            Advance Monthly Retail Sales data.
        """
        variables = [
            "cell_value",
            "data_type_code",
            "category_code",
            "seasonally_adj",
            "error_data",
        ]

        df = self.get(
            dataset="marts",
            variables=variables,
            time_period=time_period,
        )

        if clean:
            return clean_marts(df)

        return df

    def get_business_formations(
        self,
        time_period,
        geography="us:*",
        clean=True,
    ):
        """
        Retrieve Business Formation Statistics data.

        Parameters
        ----------
        time_period : str
            Census time expression, such as ``2025-01``
            or ``from 2024-01 to 2025-12``.
        geography : str, default ``us:*``
            Census API geography expression.
        clean : bool, default True
            If True, return cleaned data with readable labels.
            If False, return raw API data.

        Returns
        -------
        pandas.DataFrame
            Business Formation Statistics data.
        """
        variables = [
            "cell_value",
            "data_type_code",
            "time_slot_id",
            "error_data",
            "category_code",
            "seasonally_adj",
        ]

        df = self.get(
            dataset="bfs",
            variables=variables,
            time_period=time_period,
            geography=geography,
        )

        if clean:
            return clean_bfs(df)

        return df