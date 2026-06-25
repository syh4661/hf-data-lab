"""Command line tools for the T-Rex dataset lab."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.table import Table

from trex_lab.hub import episodes_dataframe, iter_frame_rows
from trex_lab.reports import build_metadata_summary, write_count_tables
from trex_lab.schema import vector_lengths

app = typer.Typer(no_args_is_help=True)
console = Console()


@app.command()
def summary(
    out: Path = typer.Option(Path("reports/metadata_summary.md"), help="Markdown report path."),
    counts_dir: Path = typer.Option(Path("reports"), help="Directory for count CSV outputs."),
) -> None:
    """Download only episode metadata and write summary artifacts."""

    df = episodes_dataframe()
    markdown = build_metadata_summary(df)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(markdown, encoding="utf-8")
    write_count_tables(df, counts_dir)
    console.print(f"Wrote {out} and count CSV files in {counts_dir}")


@app.command("episode")
def episode_info(episode_index: int) -> None:
    """Print one episode metadata row."""

    df = episodes_dataframe()
    if "episode_index" in df.columns:
        match = df[df["episode_index"] == episode_index]
    else:
        match = df.iloc[[episode_index]] if episode_index < len(df) else df.iloc[0:0]

    if match.empty:
        raise typer.BadParameter(f"episode_index {episode_index} was not found")

    row = match.iloc[0].dropna()
    table = Table(title=f"Episode {episode_index}")
    table.add_column("field")
    table.add_column("value", overflow="fold")
    for key, value in row.items():
        table.add_row(str(key), str(value))
    console.print(table)


@app.command("peek-frames")
def peek_frames(
    rows: int = typer.Option(3, min=1, max=25, help="Number of streamed rows to inspect."),
    episode_index: int | None = typer.Option(None, help="Optional episode_index filter."),
) -> None:
    """Stream a few frame rows and print vector lengths plus index columns."""

    table = Table(title="Streamed frame rows")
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

    for row_idx, row in enumerate(iter_frame_rows(rows=rows, episode_index=episode_index)):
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
def lerobot_peek(index: int = typer.Option(0, min=0, help="Frame index passed to LeRobotDataset.")) -> None:
    """Load one frame via LeRobotDataset and print top-level keys."""

    try:
        from lerobot.datasets.lerobot_dataset import LeRobotDataset
    except ImportError as exc:
        raise typer.BadParameter("Install the optional extra first: uv pip install -e '.[lerobot]'") from exc

    dataset = LeRobotDataset("zekaiwang/trex_dataset")
    frame: dict[str, Any] = dataset[index]

    table = Table(title=f"LeRobot frame {index}")
    table.add_column("key")
    table.add_column("type")
    table.add_column("shape/value", overflow="fold")
    for key, value in frame.items():
        shape = getattr(value, "shape", None)
        shown = str(tuple(shape)) if shape is not None else repr(value)[:120]
        table.add_row(str(key), type(value).__name__, shown)
    console.print(table)
