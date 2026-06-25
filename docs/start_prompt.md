# Start Prompt

Paste this into a new Codex thread when you want to continue work in this repo.

```text
You are working in the local repo:
C:\Users\syh20\workspace\trex_dataset_lab

Git identity for this repo should be:
syh4661 <syh20131292@gmail.com>

Context:
- This is a fresh local analysis/workbench repo for the Hugging Face dataset
  zekaiwang/trex_dataset.
- It is not yet a forked remote repository. It was scaffolded locally so we can
  inspect metadata, stream small frame samples, and build selective analysis
  tools without pulling the whole dataset.
- The upstream dataset is huge, about 1.53 TB, so do not run full downloads by
  default.
- Use metadata, streaming, and selected episodes first.
- Keep caches under ./hf_cache or another explicit local cache path.

First actions:
1. cd C:\Users\syh20\workspace\trex_dataset_lab
2. git status
3. git log -1 --format="%H%nAuthor: %an <%ae>%nCommitter: %cn <%ce>%nSubject: %s"
4. Read README.md, docs/dataset_notes.md, and docs/workplan.md.
5. If dependencies are missing, set up:
   uv venv
   uv pip install -e ".[dev]"
6. Run local checks:
   python -m compileall src scripts tests
   pytest
7. Generate the first metadata report when network access is available:
   trex-lab summary --out reports/metadata_summary.md

Working rules:
- Do not download the entire T-Rex dataset.
- Do not commit data caches, raw episodes, videos, notebooks with bulky outputs,
  or generated reports unless specifically requested.
- Prefer focused scripts/CLI utilities over one-off notebook-only work.
- When a dataset command needs network access, say exactly what it will fetch.
- If publishing is requested, create a new remote under syh4661 and push this
  local repo. Treat zekaiwang/trex_dataset as the upstream dataset source, not
  as a GitHub fork parent.

Good first task:
Install dependencies, run tests, then use the Hugging Face episodes config to
build reports/metadata_summary.md and CSV count tables for motor_primitive,
object, and target.
```
