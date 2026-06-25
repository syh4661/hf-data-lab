"""Hugging Face loading and sampling helpers."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from itertools import islice
from typing import Any

import pandas as pd
from datasets import load_dataset

from hf_data_lab.profile import DatasetProfile


def _load_dataset(
    profile: DatasetProfile,
    config: str | None,
    split: str,
    streaming: bool,
):
    if config:
        return load_dataset(profile.dataset_id, config, split=split, streaming=streaming)
    return load_dataset(profile.dataset_id, split=split, streaming=streaming)


def load_rows(
    profile: DatasetProfile,
    config: str | None = None,
    split: str | None = None,
    streaming: bool = True,
):
    """Load a dataset config for a profile."""

    resolved_config = config if config is not None else profile.default_config()
    resolved_split = split or profile.default_split
    return _load_dataset(profile, resolved_config, resolved_split, streaming=streaming)


def dataframe(
    profile: DatasetProfile,
    config: str | None = None,
    split: str | None = None,
) -> pd.DataFrame:
    """Load a non-streaming dataset config as a pandas DataFrame."""

    dataset = load_rows(profile, config=config, split=split, streaming=False)
    return dataset.to_pandas()


def iter_rows(
    profile: DatasetProfile,
    rows: int,
    config: str | None = None,
    split: str | None = None,
    where_column: str | None = None,
    where_value: str | None = None,
) -> Iterator[Mapping[str, Any]]:
    """Yield a bounded number of streamed rows, with optional string filtering."""

    dataset: Iterable[Mapping[str, Any]] = load_rows(
        profile,
        config=config,
        split=split,
        streaming=True,
    )
    if where_column is not None and where_value is not None:
        dataset = (row for row in dataset if str(row.get(where_column)) == where_value)
    yield from islice(dataset, rows)


def sample_dataframe(
    profile: DatasetProfile,
    rows: int,
    config: str | None = None,
    split: str | None = None,
    where_column: str | None = None,
    where_value: str | None = None,
) -> pd.DataFrame:
    """Collect a small streamed sample as a DataFrame."""

    return pd.DataFrame(
        iter_rows(
            profile,
            rows=rows,
            config=config,
            split=split,
            where_column=where_column,
            where_value=where_value,
        )
    )
