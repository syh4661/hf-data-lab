# HF Data Lab

Workbench for inspecting, sampling, reporting on, and analyzing Hugging Face
datasets without accidentally downloading huge corpora.

The repo started as a T-Rex dataset lab. It is now a broader Hugging Face data
workspace with T-Rex preserved as the first built-in profile.

## Quick Start

```powershell
uv venv
uv pip install -e ".[dev]"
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
docs/
  datasets/trex.md T-Rex source notes.
  start_prompt.md  Continuation prompt for future Codex sessions.
notebooks/templates/
  profile_overview.ipynb
  trex_episode.ipynb
```

## Publishing

This is a new tool repo, not a fork of the Hugging Face dataset. The intended
public remote is `https://github.com/syh4661/hf-data-lab`.
