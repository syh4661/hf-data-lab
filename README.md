# T-Rex Dataset Lab

Working repo for inspecting and experimenting with the
[zekaiwang/trex_dataset](https://huggingface.co/datasets/zekaiwang/trex_dataset)
Hugging Face dataset.

The dataset is large: Hugging Face reports 5,473,459 frames, 5,464 episodes,
about 50 hours at 30 fps, and 1.53 TB of files. This repo is intentionally set
up around metadata analysis, streaming inspection, and selective episode work.
Avoid full-frame downloads unless you really mean it.

## Quick Start

```powershell
uv venv
uv pip install -e ".[dev]"
```

Inspect episode metadata:

```powershell
trex-lab summary --out reports/metadata_summary.md
trex-lab episode 0
```

Peek at streamed frame rows without downloading the full dataset:

```powershell
trex-lab peek-frames --rows 3
trex-lab peek-frames --episode-index 0 --rows 3
```

Optional LeRobot loader check:

```powershell
uv pip install -e ".[lerobot]"
trex-lab lerobot-peek --index 0
```

## What Is In Here

```text
src/trex_lab/
  schema.py      Known feature dimensions and split helpers.
  hub.py         Hugging Face dataset loaders and streamed row helpers.
  reports.py     Metadata summary report generation.
  cli.py         trex-lab command line app.
docs/
  dataset_notes.md
  workplan.md
scripts/
  smoke.py       Local, no-network schema smoke test.
tests/
  test_schema.py
```

## Source Facts

- Dataset: `zekaiwang/trex_dataset`
- Format: LeRobotDataset v3.0
- License: MIT
- Paper: arXiv `2606.17055`
- Frame features include `observation.state` `(58,)`, `action` `(58,)`,
  and `observation.tactile_force` `(60,)`.
- Per-episode metadata includes `caption`, `motor_primitive`, `object`, and
  `target`.

See [docs/dataset_notes.md](docs/dataset_notes.md) for a compact digest.
