# HF Data Lab Workplan

## First Pass

- Keep T-Rex as the first built-in profile.
- Add more Hugging Face dataset profiles as small static configs.
- Use bounded streaming samples before any download-heavy workflow.
- Build notebook templates that read manifests and avoid committed outputs.

## Analysis Ideas

- Generate metadata count reports for each profile.
- Build curated manifests for representative rows or episodes.
- Compare state/action deltas by motor primitive for T-Rex.
- Summarize T-Rex tactile force magnitudes by hand and finger.

## Safety Rails

- Keep Hugging Face cache paths explicit.
- Avoid full dataset downloads in default commands.
- Keep generated reports, videos, caches, and output-heavy notebooks out of git.
