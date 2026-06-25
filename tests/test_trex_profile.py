from __future__ import annotations

import numpy as np
import pytest

from hf_data_lab.profiles.trex import split_state, split_tactile_force, tactile_force_array


def test_split_state_uses_documented_blocks() -> None:
    blocks = split_state(np.arange(58))

    assert blocks["left_arm"].tolist() == list(range(0, 7))
    assert blocks["left_hand"].tolist() == list(range(7, 29))
    assert blocks["right_arm"].tolist() == list(range(29, 36))
    assert blocks["right_hand"].tolist() == list(range(36, 58))


def test_tactile_force_shape_and_labels() -> None:
    force = tactile_force_array(np.arange(60))
    split = split_tactile_force(np.arange(60))

    assert force.shape == (2, 5, 6)
    assert split["left"]["thumb"]["Fx"] == 0.0
    assert split["left"]["thumb"]["Mz"] == 5.0
    assert split["right"]["pinky"]["Mz"] == 59.0


def test_wrong_state_length_raises() -> None:
    with pytest.raises(ValueError):
        split_state(np.arange(57))
