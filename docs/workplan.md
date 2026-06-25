# Workplan

## First Pass

- Profile `episodes` metadata: primitive, object, target, and caption coverage.
- Sample a few streamed frame rows and validate vector dimensions.
- Pick a small episode subset for deeper inspection.
- Wire optional LeRobot loading for frame/image/video access.

## Analysis Ideas

- Compare state/action deltas by motor primitive.
- Summarize tactile force magnitudes by hand and finger.
- Build a small curated manifest of representative episodes.
- Create one replay/visualization notebook once dependencies are installed.

## Safety Rails

- Keep Hugging Face cache paths explicit.
- Avoid full dataset downloads in default commands.
- Keep generated reports, videos, and caches out of git.
