"""Local smoke test that does not touch the network."""

from __future__ import annotations

import numpy as np

from hf_data_lab.profiles.trex import split_state, split_tactile_force


def main() -> None:
    state = split_state(np.arange(58))
    tactile = split_tactile_force(np.arange(60))
    print("state blocks:", {key: value.shape for key, value in state.items()})
    print("left thumb wrench:", tactile["left"]["thumb"])


if __name__ == "__main__":
    main()
