# HF Data Lab

Workbench for inspecting, sampling, reporting on, and analyzing Hugging Face
datasets without accidentally downloading huge corpora.

The repo started as a T-Rex dataset lab. It is now a broader Hugging Face data
workspace with T-Rex preserved as the first built-in profile.

## Quick Start

```powershell
uv sync --extra dev
```

List and inspect supported profiles:

```powershell
hf-data-lab profiles
hf-data-lab inspect --profile trex
```

Generate metadata reports:

```powershell
hf-data-lab summary --profile trex --out reports/trex/metadata_summary.md
```

Stream a bounded sample and optionally save it as a manifest:

```powershell
hf-data-lab sample --profile trex --config episodes --rows 5
hf-data-lab sample --profile trex --config frames --rows 100 --out data/manifests/trex_sample.parquet
```

T-Rex compatibility commands still work:

```powershell
trex-lab summary --profile trex
trex-lab peek-frames --rows 3
```

## Notebook Templates

Templates live in `notebooks/templates/` and are tracked by git. Working
notebooks directly under `notebooks/` are ignored so bulky outputs stay local.

- `profile_overview.ipynb`: profile metadata counts, schema preview, split-level
  sample checks.
- `trex_episode.ipynb`: selected T-Rex episode metadata, state/action trajectory
  scaffolding, tactile force heatmap scaffolding.
- `trex_visual_quickstart.ipynb`: Colab-style T-Rex browsing with metadata
  filters, one-episode trajectory plots, and optional camera/tactile video grids.

Open a working copy of the visual T-Rex quickstart:

```powershell
cd C:\Users\syh20\workspace\hf-data-lab
uv sync --extra dev --extra video
$env:HF_HOME = (Join-Path (Get-Location) "hf_cache")
Copy-Item notebooks\templates\trex_visual_quickstart.ipynb notebooks\trex_visual_quickstart.ipynb -Force
uv run --extra dev --extra video jupyter lab notebooks\trex_visual_quickstart.ipynb
```

The `video` extra installs `av`, OpenCV, and Hugging Face Xet support for the
optional camera/tactile video cells. Leave `FETCH_VIDEOS = False` to browse
metadata and plots only; switch it to `True` inside the notebook when you
intentionally want to fetch episode video files.

## T-Rex Episode Video

For the richest viewer, use LeRobot's official Rerun-based dataset visualizer.
It can show camera streams, states, and actions for one selected episode. This
path currently expects Python 3.12 or newer:

```powershell
uv sync --extra lerobot
uv run --extra lerobot lerobot-dataset-viz --repo-id zekaiwang/trex_dataset --episode-index 0
```

For a lightweight browser-only player, generate a local HTML file from the
cached LeRobot MP4 files:

```powershell
uv sync --extra dev --extra video
$env:HF_HOME = (Join-Path (Get-Location) "hf_cache")
uv run --extra dev --extra video hf-data-lab trex-player --episode-index 0 --streams rgb
```

The HTML player writes to `reports/trex/episode_0_player.html` by default. Use
`--streams all` to include tactile streams too, and raise `--max-gb` only when a
larger episode video fetch is intentional.

## Built-In Profiles

| profile | dataset | role |
| --- | --- | --- |
| `trex` | `zekaiwang/trex_dataset` | tactile-reactive bimanual manipulation dataset |

The T-Rex dataset is large: Hugging Face reports about 1.53 TB of files. Default
commands use metadata or bounded streaming samples. Do not run full downloads
unless that is intentional.

## Project Layout

```text
src/hf_data_lab/
  profile.py       DatasetProfile model.
  registry.py      Built-in profile registry.
  hub.py           Hugging Face loading and bounded sampling helpers.
  reports.py       Markdown/CSV/sample writers.
  cli.py           hf-data-lab and trex-lab command line app.
  profiles/trex.py T-Rex profile plus state/tactile schema helpers.
  profiles/trex_player.py HTML episode player helpers.
docs/
  datasets/trex.md T-Rex source notes.
  start_prompt.md  Continuation prompt for future Codex sessions.
notebooks/templates/
  profile_overview.ipynb
  trex_episode.ipynb
  trex_visual_quickstart.ipynb
```

## Publishing

This is a new tool repo, not a fork of the Hugging Face dataset. The intended
public remote is `https://github.com/syh4661/hf-data-lab`.
