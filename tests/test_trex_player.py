from __future__ import annotations

import json

import pandas as pd

from hf_data_lab.profiles.trex_player import write_episode_player


def test_write_episode_player_for_local_lerobot_root(tmp_path) -> None:
    root = tmp_path / "trex_root"
    episode_dir = root / "meta" / "episodes" / "chunk-000"
    episode_dir.mkdir(parents=True)

    video_keys = (
        "observation.images.head_left",
        "observation.images.left_wrist",
        "observation.images.right_wrist",
    )
    info = {
        "video_path": "videos/{video_key}/chunk-{chunk_index:03d}/file-{file_index:03d}.mp4",
        "features": {key: {"dtype": "video"} for key in video_keys},
    }
    (root / "meta" / "info.json").write_text(json.dumps(info), encoding="utf-8")

    episode = {
        "episode_index": 7,
        "length": 90,
        "caption": "Move the left hand toward the book.",
        "motor_primitive": "reach",
        "object": "books",
        "target": None,
    }
    for key in video_keys:
        episode[f"videos/{key}/chunk_index"] = 0
        episode[f"videos/{key}/file_index"] = 0
        episode[f"videos/{key}/from_timestamp"] = 1.0
        episode[f"videos/{key}/to_timestamp"] = 4.0
        path = root / "videos" / key / "chunk-000" / "file-000.mp4"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")

    pd.DataFrame([episode]).to_parquet(episode_dir / "file-000.parquet")

    output = tmp_path / "out" / "episode_7_player.html"
    written = write_episode_player(
        source=str(root),
        episode_index=7,
        output=output,
        cache_dir=tmp_path / "unused_cache",
        streams="rgb",
        max_gb=0.01,
    )

    html = written.read_text(encoding="utf-8")
    assert written == output
    assert "episode 7 | reach | books" in html
    assert "Move the left hand toward the book." in html
    assert "observation.images.head_left" in html
    assert "episode duration: 3.00s" in html
    assert 'id="play-pause"' in html
    assert 'id="pause"' not in html
