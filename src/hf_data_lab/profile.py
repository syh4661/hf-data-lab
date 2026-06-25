"""Profile model for supported Hugging Face datasets."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DatasetProfile:
    """Static configuration for a dataset this workbench knows how to handle."""

    key: str
    name: str
    dataset_id: str
    description: str
    default_split: str = "train"
    metadata_config: str | None = None
    sample_config: str | None = None
    metadata_columns: tuple[str, ...] = field(default_factory=tuple)
    count_columns: tuple[str, ...] = field(default_factory=tuple)
    row_preview_columns: tuple[str, ...] = field(default_factory=tuple)
    notes: tuple[str, ...] = field(default_factory=tuple)

    def default_config(self) -> str | None:
        """Return the preferred config for general row sampling."""

        return self.sample_config or self.metadata_config
