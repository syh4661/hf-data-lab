"""Report builders for profile metadata."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from hf_data_lab.profile import DatasetProfile


def _top_counts(df: pd.DataFrame, column: str, n: int = 15) -> pd.Series:
    if column not in df.columns:
        return pd.Series(dtype="int64")
    return df[column].fillna("<null>").value_counts().head(n)


def _series_to_markdown_table(series: pd.Series, name: str) -> str:
    if series.empty:
        return f"### Top {name}\n\nColumn not present.\n"

    rows = [f"### Top {name}", "", "| value | count |", "| --- | ---: |"]
    rows.extend(f"| {idx} | {count} |" for idx, count in series.items())
    return "\n".join(rows) + "\n"


def build_metadata_summary(df: pd.DataFrame, profile: DatasetProfile) -> str:
    """Build a compact markdown metadata summary for a profile."""

    lines = [
        f"# {profile.name} Metadata Summary",
        "",
        f"- Profile: `{profile.key}`",
        f"- Dataset: `{profile.dataset_id}`",
        f"- Rows: {len(df):,}",
    ]
    for column in profile.metadata_columns:
        if column in df.columns:
            lines.append(f"- Unique {column}: {df[column].nunique(dropna=True):,}")
    lines.append("")

    sections = [
        _series_to_markdown_table(_top_counts(df, column), column)
        for column in profile.count_columns
    ]
    return "\n".join(lines + sections)


def write_count_tables(df: pd.DataFrame, profile: DatasetProfile, out_dir: Path) -> None:
    """Write reusable CSV count tables for a profile's configured count columns."""

    out_dir.mkdir(parents=True, exist_ok=True)
    for column in profile.count_columns:
        if column not in df.columns:
            continue
        counts = _top_counts(df, column, n=len(df)).rename_axis(column).reset_index(name="count")
        counts.to_csv(out_dir / f"{column}_counts.csv", index=False)


def write_sample(df: pd.DataFrame, out: Path) -> None:
    """Write a sampled manifest based on the output suffix."""

    out.parent.mkdir(parents=True, exist_ok=True)
    suffix = out.suffix.lower()
    if suffix == ".parquet":
        df.to_parquet(out, index=False)
    elif suffix == ".csv":
        df.to_csv(out, index=False)
    elif suffix in {".json", ".jsonl"}:
        df.to_json(out, orient="records", lines=suffix == ".jsonl")
    else:
        msg = "Sample output must end with .parquet, .csv, .json, or .jsonl"
        raise ValueError(msg)
