"""HTML episode player helpers for the T-Rex profile."""

from __future__ import annotations

import html
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote

import pandas as pd

from hf_data_lab.profiles.trex import FINGERS, HANDS

RGB_VIDEO_KEYS = (
    "observation.images.head_left",
    "observation.images.left_wrist",
    "observation.images.right_wrist",
)


@dataclass(frozen=True)
class VideoStream:
    """One video stream needed by the local HTML player."""

    key: str
    label: str
    path: Path
    start: float
    end: float

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def is_local_source(source: str) -> bool:
    """Return whether source is a local LeRobot-style dataset root."""

    root = Path(source)
    return root.exists() and (root / "meta" / "info.json").exists()


def ensure_meta_root(source: str, cache_dir: Path) -> Path:
    """Return a local root with T-Rex meta files available."""

    if is_local_source(source):
        return Path(source)

    if (cache_dir / "meta" / "info.json").exists() and any(
        (cache_dir / "meta" / "episodes").glob("**/*.parquet")
    ):
        return cache_dir

    from huggingface_hub import snapshot_download

    snapshot_download(
        repo_id=source,
        repo_type="dataset",
        allow_patterns=["meta/**"],
        local_dir=str(cache_dir),
    )
    return cache_dir


def load_info(root: Path) -> dict[str, Any]:
    """Read meta/info.json."""

    return json.loads((root / "meta" / "info.json").read_text(encoding="utf-8"))


def load_episode_metadata(root: Path) -> pd.DataFrame:
    """Read upstream meta/episodes parquet files with file pointer columns."""

    files = sorted((root / "meta" / "episodes").glob("**/*.parquet"))
    if not files:
        msg = f"No episode metadata parquet files under {root / 'meta' / 'episodes'}"
        raise FileNotFoundError(msg)
    return pd.concat([pd.read_parquet(file) for file in files], ignore_index=True)


def tactile_video_keys(info: dict[str, Any]) -> tuple[str, ...]:
    """Return tactile video keys in a stable hand/kind/finger order."""

    keys: list[str] = []
    for hand in HANDS:
        for kind in ("raw", "deform"):
            for finger in FINGERS:
                key = f"observation.images.tactile_{hand}_{kind}_{finger}"
                if key in info["features"]:
                    keys.append(key)
    return tuple(keys)


def video_keys_for_streams(info: dict[str, Any], streams: str) -> tuple[str, ...]:
    """Resolve a stream preset to video feature keys."""

    tactile_keys = tactile_video_keys(info)
    if streams == "rgb":
        return RGB_VIDEO_KEYS
    if streams == "tactile":
        return tactile_keys
    if streams == "all":
        return (*RGB_VIDEO_KEYS, *tactile_keys)
    msg = "streams must be one of: rgb, tactile, all"
    raise ValueError(msg)


def stream_label(key: str) -> str:
    """Build a short display label for a video key."""

    prefix = "observation.images."
    label = key.removeprefix(prefix).replace("_", " ")
    return label


def video_path(info: dict[str, Any], episode: pd.Series, key: str, root: Path) -> Path:
    """Resolve one video path from an episode metadata row."""

    relative = info["video_path"].format(
        video_key=key,
        chunk_index=int(episode[f"videos/{key}/chunk_index"]),
        file_index=int(episode[f"videos/{key}/file_index"]),
    )
    return root / relative


def video_streams(
    info: dict[str, Any],
    episode: pd.Series,
    keys: tuple[str, ...],
    root: Path,
) -> list[VideoStream]:
    """Build VideoStream records for an episode."""

    streams: list[VideoStream] = []
    for key in keys:
        streams.append(
            VideoStream(
                key=key,
                label=stream_label(key),
                path=video_path(info, episode, key, root),
                start=float(episode[f"videos/{key}/from_timestamp"]),
                end=float(episode[f"videos/{key}/to_timestamp"]),
            )
        )
    return streams


def missing_video_files(streams: list[VideoStream]) -> list[Path]:
    """Return selected video files that are not present locally."""

    seen: set[Path] = set()
    missing: list[Path] = []
    for stream in streams:
        if stream.path in seen:
            continue
        seen.add(stream.path)
        if not stream.path.exists():
            missing.append(stream.path)
    return missing


def download_missing_videos(
    source: str,
    root: Path,
    streams: list[VideoStream],
    max_gb: float,
) -> None:
    """Download selected missing video files after a size check."""

    if is_local_source(source):
        missing = missing_video_files(streams)
        if missing:
            files = "\n".join(str(path) for path in missing)
            msg = f"Missing local video files:\n{files}"
            raise FileNotFoundError(msg)
        return

    missing = missing_video_files(streams)
    if not missing:
        return

    from huggingface_hub import HfApi, hf_hub_download

    relative_missing = [path.relative_to(root).as_posix() for path in missing]
    siblings = HfApi().repo_info(repo_id=source, repo_type="dataset", files_metadata=True).siblings
    sizes = {sibling.rfilename: (sibling.size or 0) for sibling in siblings}
    total_gb = sum(sizes.get(path, 0) for path in relative_missing) / 1e9
    if total_gb > max_gb:
        msg = (
            f"Selected missing videos are about {total_gb:.2f} GB, "
            f"which exceeds max_gb={max_gb:.2f}. Raise --max-gb if intentional."
        )
        raise RuntimeError(msg)

    for relative_path in relative_missing:
        hf_hub_download(
            repo_id=source,
            filename=relative_path,
            repo_type="dataset",
            local_dir=str(root),
        )


def path_to_url(path: Path, output: Path) -> str:
    """Return a browser-safe relative URL from output HTML to path."""

    relative = os.path.relpath(path, output.parent)
    return quote(Path(relative).as_posix(), safe="/-._~")


def _episode_title(episode: pd.Series) -> str:
    parts = [f"episode {int(episode['episode_index'])}"]
    for column in ("motor_primitive", "object", "target"):
        value = episode.get(column)
        if isinstance(value, str) and value:
            parts.append(value)
    return " | ".join(parts)


def build_player_html(
    episode: pd.Series,
    streams: list[VideoStream],
    output: Path,
) -> str:
    """Build a standalone HTML player that syncs selected episode streams."""

    if not streams:
        raise ValueError("At least one video stream is required")

    duration = min(stream.duration for stream in streams)
    stream_payload = [
        {
            "key": stream.key,
            "label": stream.label,
            "src": path_to_url(stream.path, output),
            "start": stream.start,
            "end": stream.end,
        }
        for stream in streams
    ]
    title = _episode_title(episode)
    caption = episode.get("caption") or ""
    length = int(episode["length"]) if "length" in episode else None
    meta_text = f"frames: {length} | streams: {len(streams)} | episode duration: {duration:.2f}s"
    video_cards = "\n".join(
        f"""
        <section class="video-card">
          <div class="video-label">{html.escape(stream.label)}</div>
          <video id="video-{idx}" preload="metadata" muted playsinline></video>
        </section>
        """
        for idx, stream in enumerate(streams)
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} - T-Rex episode player</title>
  <style>
    :root {{
      color-scheme: dark;
      font-family: Inter, Segoe UI, Arial, sans-serif;
      background: #111418;
      color: #f3f6f8;
    }}
    body {{
      margin: 0;
      padding: 24px;
      background: #111418;
    }}
    header {{
      max-width: 1280px;
      margin: 0 auto 18px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 24px;
      font-weight: 700;
      letter-spacing: 0;
    }}
    .meta {{
      margin: 0;
      color: #c7d0d8;
      line-height: 1.45;
    }}
    .controls {{
      position: sticky;
      top: 0;
      z-index: 5;
      max-width: 1280px;
      margin: 0 auto 18px;
      padding: 12px;
      display: grid;
      grid-template-columns: auto auto 1fr auto;
      gap: 10px;
      align-items: center;
      background: #1b2026;
      border: 1px solid #303943;
      border-radius: 8px;
    }}
    button {{
      height: 36px;
      padding: 0 14px;
      border: 1px solid #46525e;
      border-radius: 6px;
      background: #26303a;
      color: #f3f6f8;
      cursor: pointer;
    }}
    button:hover {{
      background: #303b47;
    }}
    input[type="range"] {{
      width: 100%;
    }}
    .time {{
      min-width: 128px;
      text-align: right;
      color: #c7d0d8;
      font-variant-numeric: tabular-nums;
    }}
    main {{
      max-width: 1280px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 14px;
    }}
    .video-card {{
      border: 1px solid #303943;
      border-radius: 8px;
      background: #171c22;
      overflow: hidden;
    }}
    .video-label {{
      padding: 9px 11px;
      color: #d9e1e8;
      border-bottom: 1px solid #303943;
      font-size: 14px;
    }}
    video {{
      display: block;
      width: 100%;
      aspect-ratio: 16 / 9;
      background: #050608;
      object-fit: contain;
    }}
    @media (max-width: 720px) {{
      body {{
        padding: 12px;
      }}
      .controls {{
        grid-template-columns: repeat(2, auto);
      }}
      .controls input,
      .controls .time {{
        grid-column: 1 / -1;
      }}
      .time {{
        text-align: left;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>{html.escape(title)}</h1>
    <p class="meta">{html.escape(str(caption))}</p>
    <p class="meta">{html.escape(meta_text)}</p>
  </header>
  <section class="controls">
    <button id="play-pause" aria-pressed="false">Play</button>
    <button id="restart">Restart</button>
    <input id="scrub" type="range" min="0" max="{duration:.6f}" value="0" step="0.033333">
    <div class="time"><span id="now">0.00</span>s / {duration:.2f}s</div>
  </section>
  <main>
    {video_cards}
  </main>
  <script>
    const streams = {json.dumps(stream_payload, indent=4)};
    const duration = {duration:.12f};
    const videos = streams.map((stream, index) => {{
      const video = document.getElementById(`video-${{index}}`);
      video.src = stream.src;
      video.dataset.start = stream.start;
      video.dataset.end = stream.end;
      video.addEventListener("loadedmetadata", () => {{
        if (Number.isFinite(video.duration)) {{
          video.currentTime = stream.start;
        }}
      }});
      video.addEventListener("click", () => {{
        if (video.paused) {{
          playAll();
        }} else {{
          pauseAll();
        }}
      }});
      return video;
    }});

    const leader = videos[0];
    const scrub = document.getElementById("scrub");
    const now = document.getElementById("now");
    const playPause = document.getElementById("play-pause");

    function setPlaying(isPlaying) {{
      playPause.textContent = isPlaying ? "Pause" : "Play";
      playPause.setAttribute("aria-pressed", String(isPlaying));
    }}

    function logicalTime() {{
      return Math.max(0, Math.min(duration, leader.currentTime - streams[0].start));
    }}

    function setLogicalTime(t) {{
      const clamped = Math.max(0, Math.min(duration, t));
      videos.forEach((video, index) => {{
        video.currentTime = streams[index].start + clamped;
      }});
      scrub.value = clamped.toFixed(6);
      now.textContent = clamped.toFixed(2);
    }}

    function syncFollowers() {{
      const t = logicalTime();
      videos.slice(1).forEach((video, offset) => {{
        const stream = streams[offset + 1];
        const target = stream.start + t;
        if (Math.abs(video.currentTime - target) > 0.12) {{
          video.currentTime = target;
        }}
      }});
      scrub.value = t.toFixed(6);
      now.textContent = t.toFixed(2);
      if (t >= duration - 0.04) {{
        pauseAll();
      }}
    }}

    function playAll() {{
      syncFollowers();
      videos.forEach((video) => video.play());
      setPlaying(true);
    }}

    function pauseAll() {{
      videos.forEach((video) => video.pause());
      setPlaying(false);
    }}

    playPause.addEventListener("click", () => {{
      if (leader.paused) {{
        playAll();
      }} else {{
        pauseAll();
      }}
    }});
    document.getElementById("restart").addEventListener("click", () => {{
      pauseAll();
      setLogicalTime(0);
    }});
    scrub.addEventListener("input", () => {{
      pauseAll();
      setLogicalTime(Number(scrub.value));
    }});
    leader.addEventListener("timeupdate", syncFollowers);
    setInterval(() => {{
      if (!leader.paused) {{
        syncFollowers();
      }}
    }}, 350);
  </script>
</body>
</html>
"""


def write_episode_player(
    source: str,
    episode_index: int,
    output: Path,
    cache_dir: Path,
    streams: str,
    max_gb: float,
) -> Path:
    """Fetch selected videos if needed and write a local HTML episode player."""

    root = ensure_meta_root(source, cache_dir)
    info = load_info(root)
    episodes = load_episode_metadata(root)
    match = episodes[episodes["episode_index"].eq(episode_index)]
    if match.empty:
        msg = f"episode_index {episode_index} was not found"
        raise ValueError(msg)

    episode = match.iloc[0]
    keys = video_keys_for_streams(info, streams)
    selected_streams = video_streams(info, episode, keys, root)
    download_missing_videos(source, root, selected_streams, max_gb=max_gb)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_player_html(episode, selected_streams, output), encoding="utf-8")
    return output
