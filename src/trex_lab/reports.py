"""Report builders for T-Rex metadata."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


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


def build_metadata_summary(df: pd.DataFrame) -> str:
    """Build a compact markdown summary for the episodes config."""

    lines = [
        "# T-Rex Episode Metadata Summary",
        "",
        f"- Rows: {len(df):,}",
    ]
    for column in ("caption", "motor_primitive", "object", "target"):
        if column in df.columns:
            lines.append(f"- Unique {column}: {df[column].nunique(dropna=True):,}")
    lines.append("")

    sections = [
        _series_to_markdown_table(_top_counts(df, "motor_primitive"), "motor primitives"),
        _series_to_markdown_table(_top_counts(df, "object"), "objects"),
        _series_to_markdown_table(_top_counts(df, "target"), "targets"),
    ]
    return "\n".join(lines + sections)


def write_count_tables(df: pd.DataFrame, out_dir: Path) -> None:
    """Write reusable CSV count tables for common metadata columns."""

    out_dir.mkdir(parents=True, exist_ok=True)
    for column in ("motor_primitive", "object", "target"):
        if column not in df.columns:
            continue
        counts = _top_counts(df, column, n=len(df)).rename_axis(column).reset_index(name="count")
        counts.to_csv(out_dir / f"{column}_counts.csv", index=False)
