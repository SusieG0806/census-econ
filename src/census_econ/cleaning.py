import pandas as pd


COLUMN_RENAMES = {
    "cell_value": "value",
    "data_type_code": "data_type",
    "category_code": "category",
    "seasonally_adj": "seasonally_adjusted",
    "error_data": "is_error",
    "time": "date",
}


RESCONST_DATA_TYPE_LABELS = {
    "SINGLE": "Single-family",
    "MULTI": "Multi-family",
    "TOTAL": "Total",
    "E_SINGLE": "Single-family error",
    "E_MULTI": "Multi-family error",
    "E_TOTAL": "Total error",
}


RESCONST_CATEGORY_LABELS = {
    "PERMITS": "Building permits",
    "APERMITS": "Annualized building permits",
    "STARTS": "Housing starts",
    "ASTARTS": "Annualized housing starts",
    "COMPLETIONS": "Housing completions",
    "ACOMPLETIONS": "Annualized housing completions",
    "UNDERCONST": "Housing units under construction",
    "AUTHNOTSTD": "Authorized but not started",
}


MARTS_DATA_TYPE_LABELS = {
    "SM": "Sales - Monthly",
    "MPCSM": "Month-to-month percent change in sales",
    "E_SM": "Sales - Monthly error",
    "E_MPCSM": "Month-to-month percent change error",
}


MARTS_CATEGORY_LABELS = {
    "44X72": "Retail trade and food services",
    "44Y72": "Retail trade and food services, excluding motor vehicles",
    "441": "Motor vehicle and parts dealers",
    "442": "Furniture and home furnishings stores",
    "443": "Electronics and appliance stores",
    "444": "Building material and garden equipment and supplies dealers",
    "445": "Food and beverage stores",
    "446": "Health and personal care stores",
    "447": "Gasoline stations",
    "448": "Clothing and clothing accessories stores",
    "451": "Sporting goods, hobby, musical instrument, and book stores",
    "452": "General merchandise stores",
    "453": "Miscellaneous store retailers",
    "454": "Nonstore retailers",
    "722": "Food services and drinking places",
}


BFS_DATA_TYPE_LABELS = {
    "BA_BA": "Business Applications",
    "BA_CBA": "Business Applications from Corporations",
    "BA_HBA": "High-Propensity Business Applications",
    "BA_WBA": "Business Applications with Planned Wages",
    "BF_BF4Q": "Business Formations within 4 Quarters",
    "BF_BF8Q": "Business Formations within 8 Quarters",
    "BF_PBF4Q": "Projected Business Formations within 4 Quarters",
    "BF_PBF8Q": "Projected Business Formations within 8 Quarters",
    "BF_SBF4Q": "Spliced Business Formations within 4 Quarters",
    "BF_SBF8Q": "Spliced Business Formations within 8 Quarters",
    "BF_DUR4Q": (
        "Average Duration from Business Application "
        "to Formation within 4 Quarters"
    ),
    "BF_DUR8Q": (
        "Average Duration from Business Application "
        "to Formation within 8 Quarters"
    ),
}


def _convert_yes_no(series):
    """
    Convert Census yes/no values to pandas nullable booleans.
    """
    return (
        series
        .map(
            {
                "yes": True,
                "no": False,
            }
        )
        .astype("boolean")
    )


def _clean_common_columns(df):
    """
    Apply common cleaning operations used by EITS datasets.
    """
    result = df.copy()

    result = result.rename(
        columns=COLUMN_RENAMES
    )

    if "value" in result.columns:
        result["value"] = pd.to_numeric(
            result["value"],
            errors="coerce",
        )

    if "date" in result.columns:
        result["date"] = pd.to_datetime(
            result["date"],
            errors="coerce",
        )

    if "seasonally_adjusted" in result.columns:
        result["seasonally_adjusted"] = (
            _convert_yes_no(
                result["seasonally_adjusted"]
            )
        )

    if "is_error" in result.columns:
        result["is_error"] = (
            _convert_yes_no(
                result["is_error"]
            )
        )

    return result


def clean_resconst(df):
    """
    Clean New Residential Construction API results.
    """
    result = _clean_common_columns(df)

    if "data_type" in result.columns:
        result["data_type_label"] = (
            result["data_type"]
            .map(RESCONST_DATA_TYPE_LABELS)
            .fillna(result["data_type"])
        )

    if "category" in result.columns:
        result["category_label"] = (
            result["category"]
            .map(RESCONST_CATEGORY_LABELS)
            .fillna(result["category"])
        )

    return result


def clean_marts(df):
    """
    Clean Advance Monthly Retail Sales API results.
    """
    result = _clean_common_columns(df)

    if "data_type" in result.columns:
        result["data_type_label"] = (
            result["data_type"]
            .map(MARTS_DATA_TYPE_LABELS)
            .fillna(result["data_type"])
        )

    if "category" in result.columns:
        result["category_label"] = (
            result["category"]
            .map(MARTS_CATEGORY_LABELS)
            .fillna(result["category"])
        )

    return result


def clean_bfs(df):
    """
    Clean Business Formation Statistics API results.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw BFS DataFrame returned by CensusEconClient.

    Returns
    -------
    pandas.DataFrame
        Cleaned BFS data with readable labels,
        numeric values, booleans, and parsed dates.
    """
    result = _clean_common_columns(df)

    if "data_type" in result.columns:
        result["data_type_label"] = (
            result["data_type"]
            .map(BFS_DATA_TYPE_LABELS)
            .fillna(result["data_type"])
        )

    if "us" in result.columns:
        result = result.rename(
            columns={
                "us": "geography_code",
            }
        )

        result["geography_label"] = "United States"

    return result