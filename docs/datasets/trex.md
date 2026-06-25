# T-Rex Dataset Notes

Source: https://huggingface.co/datasets/zekaiwang/trex_dataset

## Snapshot

- Name: T-Rex Dataset
- Profile key: `trex`
- Task area: tactile-reactive bimanual manipulation
- Robot: Dexmate Vega-1 dual arm with two Sharpa Wave dexterous hands
- Format: LeRobotDataset v3.0
- License: MIT
- Paper: arXiv 2606.17055
- Episodes: 5,464
- Frames: 5,473,459, about 50 hours at 30 fps
- File size: about 1.53 TB on Hugging Face

## Core Features

Per-frame rows:

| feature | shape | note |
| --- | ---: | --- |
| `observation.state` | `(58,)` | `[L_arm 7, L_hand 22, R_arm 7, R_hand 22]` |
| `action` | `(58,)` | target joint positions, same layout |
| `observation.tactile_force` | `(60,)` | `(left, right) x five fingers x six-axis wrench` |

Video streams:

- 3 RGB cameras: `head_left`, `left_wrist`, `right_wrist`
- 10 raw tactile videos
- 10 tactile deformation videos

Per-episode metadata:

- `caption`
- `motor_primitive`
- `object`
- `target`

## Practical Notes

- Use the `episodes` config for a readable table of contents.
- Use the `frames` config with streaming for small peeks.
- Prefer LeRobot or upstream quickstart tools for selective episode replay.
- Tactile videos are lossless grayscale H.264 and should be decoded through the
  luma plane, for example with PyAV `frame.to_ndarray(format="gray")`.
