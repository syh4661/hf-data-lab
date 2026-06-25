# Start Prompt

Paste this into a new Codex thread when you want to continue work in this repo.

```text
You are working in the local repo:
C:\Users\syh20\workspace\hf-data-lab

Git identity for this repo should be:
syh4661 <syh20131292@gmail.com>

Context:
- This is HF Data Lab, a local workbench for inspecting, sampling, reporting on,
  and analyzing Hugging Face datasets.
- It started as a T-Rex-specific lab and now treats T-Rex as the first built-in
  dataset profile: trex -> zekaiwang/trex_dataset.
- It is not a fork of the Hugging Face dataset. It is a separate tool repo.
- The intended public remote is https://github.com/syh4661/hf-data-lab.
- T-Rex is huge, about 1.53 TB, so do not run full downloads by default.
- Use metadata, streaming, manifests, and selected rows/episodes first.
- Keep caches under ./hf_cache or another explicit local cache path.

First actions:
1. cd C:\Users\syh20\workspace\hf-data-lab
2. git status
3. git log -1 --format="%H%nAuthor: %an <%ae>%nCommitter: %cn <%ce>%nSubject: %s"
4. Read README.md, docs/workplan.md, and docs/datasets/trex.md.
5. If dependencies are missing, set up:
   uv venv
   uv pip install -e ".[dev]"
6. Run local checks:
   python -m compileall src scripts tests
   pytest
7. Inspect the built-in profile:
   hf-data-lab profiles
   hf-data-lab inspect --profile trex

Working rules:
- Do not download the entire T-Rex dataset.
- Do not commit data caches, raw episodes, videos, notebooks with bulky outputs,
  or generated reports unless specifically requested.
- Prefer profile-aware CLI utilities and notebook templates over one-off scripts.
- When a dataset command needs network access, say exactly what it will fetch.
- If publishing is requested and gh is authenticated, push to syh4661/hf-data-lab.

Good first task:
Install dependencies, run tests, then use the Hugging Face episodes config to
build reports/trex/metadata_summary.md and CSV count tables for motor_primitive,
object, and target.
```
