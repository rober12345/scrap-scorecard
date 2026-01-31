import pandas as pd


def calculate_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds calculated columns to a process table:
    - Total OK
    - Scrap %
    """
    df = df.copy()

    df["Total OK"] = df["Approved Units"] * df["pcs per assy"]

    df["Scrap %"] = (
        df["Scrap pcs"] / df["Total OK"]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100

    return df


def calculate_totals(df: pd.DataFrame) -> tuple:
    """
    Returns:
    - total_ok
    - total_scrap
    - scrap_percent
    """
    total_ok = df["Total OK"].sum()
    total_scrap = df["Scrap pcs"].sum()

    scrap_percent = (
        (total_scrap / total_ok) * 100
        if total_ok > 0
        else 0
    )

    return total_ok, total_scrap, scrap_percent


def merge_projects(*dfs: pd.DataFrame) -> pd.DataFrame:
    """
    Merges multiple process tables into a single project summary.
    Used for Scrap % per Project chart.
    """
    all_data = pd.concat(dfs, ignore_index=True)
    all_data = all_data[all_data["Project"] != ""]

    summary = all_data.groupby("Project", as_index=False).agg(
        Total_OK=("Total OK", "sum"),
        Scrap_pcs=("Scrap pcs", "sum"),
    )

    summary["Scrap %"] = (
        summary["Scrap_pcs"] / summary["Total_OK"]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100

    return summary
