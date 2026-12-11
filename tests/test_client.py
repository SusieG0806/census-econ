import pandas as pd
import pytest
import requests

from census_econ import CensusEconClient, CensusEconError


class FakeResponse:
    def __init__(
        self,
        json_data=None,
        status_code=200,
        text="",
        headers=None,
    ):
        self._json_data = json_data
        self.status_code = status_code
        self.text = text
        self.headers = headers or {}

    def json(self):
        return self._json_data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(
                f"HTTP {self.status_code}"
            )


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv(
        "CENSUS_API_KEY",
        raising=False,
    )

    with pytest.raises(
        CensusEconError,
        match="No Census API key found",
    ):
        CensusEconClient()


def test_get_returns_dataframe(monkeypatch):
    fake_json = [
        [
            "cell_value",
            "data_type_code",
            "category_code",
            "time",
        ],
        [
            "100",
            "TOTAL",
            "STARTS",
            "2025-01",
        ],
        [
            "200",
            "SINGLE",
            "PERMITS",
            "2025-01",
        ],
    ]

    def fake_get(*args, **kwargs):
        return FakeResponse(
            json_data=fake_json,
            status_code=200,
        )

    monkeypatch.setattr(
        requests,
        "get",
        fake_get,
    )

    client = CensusEconClient(
        api_key="fake-key"
    )

    df = client.get(
        dataset="resconst",
        variables=[
            "cell_value",
            "data_type_code",
            "category_code",
        ],
        time_period="2025-01",
    )

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (2, 4)

    assert list(df.columns) == [
        "cell_value",
        "data_type_code",
        "category_code",
        "time",
    ]

    assert df.loc[0, "cell_value"] == "100"


def test_http_error(monkeypatch):
    def fake_get(*args, **kwargs):
        return FakeResponse(
            status_code=404,
        )

    monkeypatch.setattr(
        requests,
        "get",
        fake_get,
    )

    client = CensusEconClient(
        api_key="fake-key"
    )

    with pytest.raises(
        CensusEconError,
        match="Census API request failed",
    ):
        client.get(
            dataset="not_a_dataset",
            variables=["cell_value"],
            time_period="2025-01",
        )


def test_rate_limit_retries(monkeypatch):
    responses = [
        FakeResponse(
            status_code=429,
            headers={"Retry-After": "0"},
        ),
        FakeResponse(
            status_code=200,
            json_data=[
                ["cell_value", "time"],
                ["100", "2025-01"],
            ],
        ),
    ]

    call_count = {"value": 0}

    def fake_get(*args, **kwargs):
        response = responses[
            call_count["value"]
        ]
        call_count["value"] += 1
        return response

    monkeypatch.setattr(
        requests,
        "get",
        fake_get,
    )

    monkeypatch.setattr(
        "census_econ.client.time.sleep",
        lambda seconds: None,
    )

    client = CensusEconClient(
        api_key="fake-key",
        max_retries=3,
    )

    df = client.get(
        dataset="resconst",
        variables=["cell_value"],
        time_period="2025-01",
    )

    assert call_count["value"] == 2
    assert df.loc[0, "cell_value"] == "100"


def test_timeout_retries(monkeypatch):
    call_count = {"value": 0}

    def fake_get(*args, **kwargs):
        call_count["value"] += 1

        if call_count["value"] == 1:
            raise requests.Timeout()

        return FakeResponse(
            status_code=200,
            json_data=[
                ["cell_value", "time"],
                ["200", "2025-01"],
            ],
        )

    monkeypatch.setattr(
        requests,
        "get",
        fake_get,
    )

    monkeypatch.setattr(
        "census_econ.client.time.sleep",
        lambda seconds: None,
    )

    client = CensusEconClient(
        api_key="fake-key",
        max_retries=3,
    )

    df = client.get(
        dataset="resconst",
        variables=["cell_value"],
        time_period="2025-01",
    )

    assert call_count["value"] == 2
    assert df.loc[0, "cell_value"] == "200"