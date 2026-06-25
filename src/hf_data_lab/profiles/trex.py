"""T-Rex dataset profile and schema helpers."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import NDArray

from hf_data_lab.profile import DatasetProfile

DATASET_ID = "zekaiwang/trex_dataset"

PROFILE = DatasetProfile(
    key="trex",
    name="T-Rex Dataset",
    dataset_id=DATASET_ID,
    description="Tactile-reactive bimanual manipulation dataset in LeRobotDataset format.",
    metadata_config="episodes",
    sample_config="frames",
    metadata_columns=("caption", "motor_primitive", "object", "target"),
    count_columns=("motor_primitive", "object", "target"),
    row_preview_columns=(
        "episode_index",
        "frame_index",
        "timestamp",
        "observation.state",
        "action",
        "observation.tactile_force",
    ),
    notes=(
        "Large dataset: Hugging Face reports about 1.53 TB of files.",
        "Use metadata, streaming, and selected episodes before downloading media.",
        "Frame vectors use 58-D state/action and 60-D tactile force layouts.",
    ),
)

STATE_DIM = 58
ACTION_DIM = 58
TACTILE_FORCE_DIM = 60

ARM_JOINTS = 7
HAND_JOINTS = 22

FINGERS = ("thumb", "index", "middle", "ring", "pinky")
HANDS = ("left", "right")
WRENCH_AXES = ("Fx", "Fy", "Fz", "Mx", "My", "Mz")

STATE_SLICES: Mapping[str, slice] = {
    "left_arm": slice(0, 7),
    "left_hand": slice(7, 29),
    "right_arm": slice(29, 36),
    "right_hand": slice(36, 58),
}


def as_vector(
    values: Sequence[float] | NDArray[np.number],
    expected_dim: int,
    name: str,
) -> NDArray:
    """Return values as a 1-D numpy vector and validate its documented size."""

    import numpy as np

    vector = np.asarray(values)
    if vector.ndim != 1:
        vector = vector.reshape(-1)
    if vector.size != expected_dim:
        msg = f"{name} must have {expected_dim} values; got {vector.size}"
        raise ValueError(msg)
    return vector


def split_state(values: Sequence[float] | NDArray[np.number]) -> dict[str, NDArray]:
    """Split a 58-D state or action vector into arm and hand blocks."""

    vector = as_vector(values, STATE_DIM, "state/action")
    return {name: vector[part] for name, part in STATE_SLICES.items()}


def tactile_force_array(values: Sequence[float] | NDArray[np.number]) -> NDArray:
    """Reshape the tactile force vector to hand x finger x wrench-axis."""

    vector = as_vector(values, TACTILE_FORCE_DIM, "observation.tactile_force")
    return vector.reshape(len(HANDS), len(FINGERS), len(WRENCH_AXES))


def split_tactile_force(
    values: Sequence[float] | NDArray[np.number],
) -> dict[str, dict[str, dict[str, float]]]:
    """Return tactile forces as nested dictionaries keyed by hand/finger/axis."""

    force = tactile_force_array(values)
    return {
        hand: {
            finger: {
                axis: float(force[hand_idx, finger_idx, axis_idx])
                for axis_idx, axis in enumerate(WRENCH_AXES)
            }
            for finger_idx, finger in enumerate(FINGERS)
        }
        for hand_idx, hand in enumerate(HANDS)
    }


def vector_lengths(row: Mapping[str, object]) -> dict[str, int | None]:
    """Summarize vector lengths in a T-Rex frame row."""

    keys = ("observation.state", "action", "observation.tactile_force")
    lengths: dict[str, int | None] = {}
    for key in keys:
        value = row.get(key)
        try:
            lengths[key] = len(value) if value is not None else None
        except TypeError:
            lengths[key] = None
    return lengths
