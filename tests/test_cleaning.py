import pandas as pd

from census_econ import clean_bfs, clean_marts, clean_resconst


def test_clean_resconst():
    raw = pd.DataFrame(
        {
            "cell_value": [
                "1002",
                "8",
            ],
            "data_type_code": [
                "SINGLE",
                "E_SINGLE",
            ],
            "time_slot_id": [
                "0",
                "0",
            ],
            "error_data": [
                "no",
                "yes",
            ],
            "category_code": [
                "ASTARTS",
                "STARTS",
            ],
            "seasonally_adj": [
                "yes",
                "no",
            ],
            "time": [
                "2025-01",
                "2025-02",
            ],
        }
    )

    clean = clean_resconst(raw)

    assert "value" in clean.columns
    assert "category_label" in clean.columns
    assert "data_type_label" in clean.columns

    assert clean.loc[0, "value"] == 1002

    assert (
        clean.loc[0, "category_label"]
        == "Annualized housing starts"
    )

    assert (
        clean.loc[0, "data_type_label"]
        == "Single-family"
    )

    assert clean.loc[0, "seasonally_adjusted"]
    assert not clean.loc[0, "is_error"]

    assert pd.api.types.is_datetime64_any_dtype(
        clean["date"]
    )


def test_resconst_unknown_codes_are_preserved():
    raw = pd.DataFrame(
        {
            "cell_value": ["10"],
            "data_type_code": ["UNKNOWN_TYPE"],
            "category_code": ["UNKNOWN_CATEGORY"],
            "seasonally_adj": ["yes"],
            "error_data": ["no"],
            "time": ["2025-01"],
        }
    )

    clean = clean_resconst(raw)

    assert (
        clean.loc[0, "data_type_label"]
        == "UNKNOWN_TYPE"
    )

    assert (
        clean.loc[0, "category_label"]
        == "UNKNOWN_CATEGORY"
    )


def test_clean_marts():
    raw = pd.DataFrame(
        {
            "cell_value": [
                "-11.1",
                "34429",
            ],
            "data_type_code": [
                "MPCSM",
                "SM",
            ],
            "category_code": [
                "444",
                "445",
            ],
            "seasonally_adj": [
                "no",
                "no",
            ],
            "error_data": [
                "no",
                "no",
            ],
            "time": [
                "2025-01",
                "2025-01",
            ],
        }
    )

    clean = clean_marts(raw)

    assert "value" in clean.columns
    assert "data_type_label" in clean.columns
    assert "category_label" in clean.columns
    assert "seasonally_adjusted" in clean.columns
    assert "is_error" in clean.columns
    assert "date" in clean.columns

    assert clean.loc[0, "value"] == -11.1
    assert clean.loc[1, "value"] == 34429

    assert (
        clean.loc[0, "data_type_label"]
        == "Month-to-month percent change in sales"
    )

    assert (
        clean.loc[1, "data_type_label"]
        == "Sales - Monthly"
    )

    assert (
        clean.loc[0, "category_label"]
        == "Building material and garden equipment and supplies dealers"
    )

    assert (
        clean.loc[1, "category_label"]
        == "Food and beverage stores"
    )

    assert not clean.loc[0, "seasonally_adjusted"]
    assert not clean.loc[0, "is_error"]

    assert pd.api.types.is_datetime64_any_dtype(
        clean["date"]
    )


def test_marts_unknown_codes_are_preserved():
    raw = pd.DataFrame(
        {
            "cell_value": ["10"],
            "data_type_code": ["UNKNOWN_TYPE"],
            "category_code": ["999"],
            "seasonally_adj": ["yes"],
            "error_data": ["no"],
            "time": ["2025-01"],
        }
    )

    clean = clean_marts(raw)

    assert (
        clean.loc[0, "data_type_label"]
        == "UNKNOWN_TYPE"
    )

    assert (
        clean.loc[0, "category_label"]
        == "999"
    )


def test_clean_bfs():
    raw = pd.DataFrame(
        {
            "cell_value": [
                "1077",
                "74",
            ],
            "data_type_code": [
                "BA_HBA",
                "BF_PBF4Q",
            ],
            "time_slot_id": [
                "0",
                "0",
            ],
            "error_data": [
                "no",
                "no",
            ],
            "category_code": [
                "TOTAL",
                "TOTAL",
            ],
            "seasonally_adj": [
                "no",
                "yes",
            ],
            "time": [
                "2025-01",
                "2025-01",
            ],
            "us": [
                "1",
                "1",
            ],
        }
    )

    clean = clean_bfs(raw)

    assert "value" in clean.columns
    assert "data_type_label" in clean.columns
    assert "geography_code" in clean.columns
    assert "geography_label" in clean.columns

    assert clean.loc[0, "value"] == 1077
    assert clean.loc[1, "value"] == 74

    assert (
        clean.loc[0, "data_type_label"]
        == "High-Propensity Business Applications"
    )

    assert (
        clean.loc[1, "data_type_label"]
        == "Projected Business Formations within 4 Quarters"
    )

    assert (
        clean.loc[0, "geography_label"]
        == "United States"
    )

    assert clean.loc[0, "geography_code"] == "1"

    assert not clean.loc[0, "seasonally_adjusted"]
    assert clean.loc[1, "seasonally_adjusted"]

    assert pd.api.types.is_datetime64_any_dtype(
        clean["date"]
    )


def test_bfs_unknown_data_type_is_preserved():
    raw = pd.DataFrame(
        {
            "cell_value": ["10"],
            "data_type_code": ["UNKNOWN_BFS"],
            "category_code": ["TOTAL"],
            "seasonally_adj": ["yes"],
            "error_data": ["no"],
            "time": ["2025-01"],
            "us": ["1"],
        }
    )

    clean = clean_bfs(raw)

    assert (
        clean.loc[0, "data_type_label"]
        == "UNKNOWN_BFS"
    )

    assert (
        clean.loc[0, "geography_label"]
        == "United States"
    )