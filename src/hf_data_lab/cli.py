"""Command line tools for HF Data Lab."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.table import Table

from hf_data_lab.profile import DatasetProfile
from hf_data_lab.registry import get_profile, list_profiles

app = typer.Typer(no_args_is_help=True)
console = Console()


def _profile(key: str):
    try:
        return get_profile(key)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc


def _preview_table(title: str, rows: list[dict[str, Any]], columns: tuple[str, ...]) -> Table:
    table = Table(title=title)
    shown_columns = columns or (tuple(rows[0].keys()) if rows else ())
    for column in shown_columns:
        table.add_column(column, overflow="fold")
    for row in rows:
        shown_values: list[str] = []
        for column in shown_columns:
            value = row.get(column)
            if isinstance(value, (list, tuple)) and len(value) > 8:
                shown_values.append(f"[{len(value)} values]")
            else:
                shown_values.append(str(value if value is not None else ""))
        table.add_row(*shown_values)
    return table


def _sample_preview_columns(
    profile: DatasetProfile,
    config: str | None,
    df_columns: list[str],
) -> tuple[str, ...]:
    resolved_config = config if config is not None else profile.default_config()
    if resolved_config == profile.metadata_config:
        preferred = ("episode_index", *profile.metadata_columns)
    else:
        preferred = profile.row_preview_columns

    columns = tuple(column for column in preferred if column in df_columns)
    return columns or tuple(df_columns[:8])


def _run_sample(
    profile_key: str,
    config: str | None,
    split: str | None,
    rows: int,
    out: Path | None,
    where_column: str | None,
    where_value: str | None,
) -> None:
    if (where_column is None) != (where_value is None):
        raise typer.BadParameter("--where-column and --where-value must be provided together")

    from hf_data_lab.hub import sample_dataframe
    from hf_data_lab.reports import write_sample

    selected = _profile(profile_key)
    df = sample_dataframe(
        selected,
        rows=rows,
        config=config,
        split=split,
        where_column=where_column,
        where_value=where_value,
    )
    if out is not None:
        write_sample(df, out)
        console.print(f"Wrote {len(df):,} rows to {out}")
        return

    preview_rows = df.head(min(10, len(df))).to_dict(orient="records")
    columns = _sample_preview_columns(selected, config, list(df.columns))
    console.print(_preview_table(f"{selected.key} sample", preview_rows, columns))


@app.command("profiles")
def profiles_command() -> None:
    """List built-in dataset profiles."""

    table = Table(title="HF Data Lab Profiles")
    table.add_column("profile")
    table.add_column("dataset")
    table.add_column("default config")
    table.add_column("description", overflow="fold")
    for profile in list_profiles():
        table.add_row(
            profile.key,
            profile.dataset_id,
            profile.default_config() or "<none>",
            profile.description,
        )
    console.print(table)


@app.command("inspect")
def inspect_profile(profile: str = typer.Option("trex", help="Dataset profile key.")) -> None:
    """Print static profile details without downloading data."""

    selected = _profile(profile)
    table = Table(title=f"Profile: {selected.key}")
    table.add_column("field")
    table.add_column("value", overflow="fold")
    table.add_row("name", selected.name)
    table.add_row("dataset_id", selected.dataset_id)
    table.add_row("default_split", selected.default_split)
    table.add_row("metadata_config", str(selected.metadata_config))
    table.add_row("sample_config", str(selected.sample_config))
    table.add_row("metadata_columns", ", ".join(selected.metadata_columns))
    table.add_row("count_columns", ", ".join(selected.count_columns))
    for idx, note in enumerate(selected.notes, start=1):
        table.add_row(f"note_{idx}", note)
    console.print(table)


@app.command()
def summary(
    profile: str = typer.Option("trex", help="Dataset profile key."),
    out: Path | None = typer.Option(None, help="Markdown report path."),
    counts_dir: Path | None = typer.Option(None, help="Directory for count CSV outputs."),
) -> None:
    """Download profile metadata and write summary artifacts."""

    selected = _profile(profile)
    if selected.metadata_config is None:
        raise typer.BadParameter(f"Profile {selected.key!r} has no metadata_config")

    from hf_data_lab.hub import dataframe
    from hf_data_lab.reports import build_metadata_summary, write_count_tables

    output = out or Path("reports") / selected.key / "metadata_summary.md"
    count_output_dir = counts_dir or output.parent
    df = dataframe(selected, config=selected.metadata_config)
    markdown = build_metadata_summary(df, selected)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8")
    write_count_tables(df, selected, count_output_dir)
    console.print(f"Wrote {output} and count CSV files in {count_output_dir}")


@app.command("episode")
def episode_info(
    episode_index: int,
    profile: str = typer.Option("trex", help="Dataset profile key."),
) -> None:
    """Print one metadata row by episode_index or positional index."""

    selected = _profile(profile)
    if selected.metadata_config is None:
        raise typer.BadParameter(f"Profile {selected.key!r} has no metadata_config")

    from hf_data_lab.hub import dataframe

    df = dataframe(selected, config=selected.metadata_config)
    if "episode_index" in df.columns:
        match = df[df["episode_index"] == episode_index]
    else:
        match = df.iloc[[episode_index]] if episode_index < len(df) else df.iloc[0:0]

    if match.empty:
        raise typer.BadParameter(f"episode_index {episode_index} was not found")

    row = match.iloc[0].dropna()
    table = Table(title=f"{selected.key} episode {episode_index}")
    table.add_column("field")
    table.add_column("value", overflow="fold")
    for key, value in row.items():
        table.add_row(str(key), str(value))
    console.print(table)


@app.command("sample")
def sample(
    profile: str = typer.Option("trex", help="Dataset profile key."),
    config: str | None = typer.Option(None, help="Dataset config to stream."),
    split: str | None = typer.Option(None, help="Dataset split."),
    rows: int = typer.Option(10, min=1, max=10_000, help="Number of rows to sample."),
    out: Path | None = typer.Option(None, help="Optional .parquet/.csv/.json/.jsonl output."),
    where_column: str | None = typer.Option(None, help="Optional column for string filtering."),
    where_value: str | None = typer.Option(None, help="Optional value for string filtering."),
) -> None:
    """Stream a bounded sample and optionally write it as a manifest."""

    _run_sample(
        profile_key=profile,
        config=config,
        split=split,
        rows=rows,
        out=out,
        where_column=where_column,
        where_value=where_value,
    )


@app.command("peek-rows")
def peek_rows(
    profile: str = typer.Option("trex", help="Dataset profile key."),
    config: str | None = typer.Option(None, help="Dataset config to stream."),
    rows: int = typer.Option(3, min=1, max=25, help="Number of rows to inspect."),
) -> None:
    """Stream a small sample and print profile-aware preview columns."""

    _run_sample(
        profile_key=profile,
        config=config,
        split=None,
        rows=rows,
        out=None,
        where_column=None,
        where_value=None,
    )


@app.command("peek-frames")
def peek_frames(
    rows: int = typer.Option(3, min=1, max=25, help="Number of streamed rows to inspect."),
    episode_index: int | None = typer.Option(None, help="Optional episode_index filter."),
) -> None:
    """Compatibility command for the original T-Rex frame preview."""

    where_column = "episode_index" if episode_index is not None else None
    where_value = str(episode_index) if episode_index is not None else None

    from hf_data_lab.hub import sample_dataframe
    from hf_data_lab.profiles.trex import vector_lengths

    df = sample_dataframe(
        _profile("trex"),
        rows=rows,
        config="frames",
        where_column=where_column,
        where_value=where_value,
    )

    table = Table(title="T-Rex streamed frame rows")
    for column in (
        "row",
        "episode_index",
        "frame_index",
        "timestamp",
        "state",
        "action",
        "tactile_force",
    ):
        table.add_column(column)

    for row_idx, row in enumerate(df.to_dict(orient="records")):
        lengths = vector_lengths(row)
        table.add_row(
            str(row_idx),
            str(row.get("episode_index")),
            str(row.get("frame_index")),
            str(row.get("timestamp")),
            str(lengths["observation.state"]),
            str(lengths["action"]),
            str(lengths["observation.tactile_force"]),
        )
    console.print(table)


@app.command("lerobot-peek")
def lerobot_peek(
    profile: str = typer.Option("trex", help="Dataset profile key."),
    index: int = typer.Option(0, min=0, help="Frame index passed to LeRobotDataset."),
) -> None:
    """Load one frame via LeRobotDataset and print top-level keys."""

    selected = _profile(profile)
    try:
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        msg = "Install the optional extra first: uv pip install -e '.[lerobot]'"
        raise typer.BadParameter(msg) from exc

    dataset = LeRobotDataset(selected.dataset_id)
    frame: dict[str, Any] = dataset[index]

    table = Table(title=f"LeRobot frame {index} from {selected.key}")
    table.add_column("key")
    table.add_column("type")
    table.add_column("shape/value", overflow="fold")
    for key, value in frame.items():
        shape = getattr(value, "shape", None)
        shown = str(tuple(shape)) if shape is not None else repr(value)[:120]
        table.add_row(str(key), type(value).__name__, shown)
    console.print(table)


@app.command("trex-player")
def trex_player(
    episode_index: int = typer.Option(0, help="T-Rex episode_index to play."),
    out: Path | None = typer.Option(None, help="HTML output path."),
    streams: str = typer.Option("rgb", help="Video streams to include: rgb, tactile, or all."),
    max_gb: float = typer.Option(2.0, min=0.01, help="Maximum missing video download size."),
    cache_dir: Path = typer.Option(
        Path("hf_cache") / "trex_visual_quickstart",
        help="Local T-Rex cache root.",
    ),
) -> None:
    """Write a local HTML player for one T-Rex episode."""

    from hf_data_lab.profiles.trex import DATASET_ID
    from hf_data_lab.profiles.trex_player import write_episode_player

    output = out or Path("reports") / "trex" / f"episode_{episode_index}_player.html"
    written = write_episode_player(
        source=DATASET_ID,
        episode_index=episode_index,
        output=output,
        cache_dir=cache_dir,
        streams=streams,
        max_gb=max_gb,
    )
    console.print(f"Wrote {written}")
