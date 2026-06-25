"""Hugging Face loading helpers for T-Rex."""

from __future__ import annotations

import os
from collections.abc import Iterable, Iterator, Mapping
from itertools import islice
from typing import Any

import pandas as pd
from datasets import load_dataset

from trex_lab.schema import DATASET_ID


def dataset_id() -> str:
    """Return the configured dataset id."""

    return os.getenv("TREX_DATASET_ID", DATASET_ID)


def load_episodes(split: str = "train", streaming: bool = False):
    """Load the compact per-episode metadata table."""

    return load_dataset(dataset_id(), "episodes", split=split, streaming=streaming)


def load_frames(split: str = "train", streaming: bool = True):
    """Load per-frame rows.

    Streaming is the default because the full frame table is very large.
    """

    return load_dataset(dataset_id(), "frames", split=split, streaming=streaming)


def episodes_dataframe(split: str = "train") -> pd.DataFrame:
    """Return all episode metadata as a pandas DataFrame."""

    dataset = load_episodes(split=split, streaming=False)
    return dataset.to_pandas()


def iter_frame_rows(
    rows: int,
    split: str = "train",
    episode_index: int | None = None,
) -> Iterator[Mapping[str, Any]]:
    """Yield a small number of streamed frame rows.

    Filtering by episode_index scans the stream until matching rows appear. For
    repeated episode work, prefer the LeRobot loader or the upstream quickstart
    tools, which can selectively fetch an episode.
    """

    dataset: Iterable[Mapping[str, Any]] = load_frames(split=split, streaming=True)
    if episode_index is not None:
        dataset = (row for row in dataset if row.get("episode_index") == episode_index)
    yield from islice(dataset, rows)
