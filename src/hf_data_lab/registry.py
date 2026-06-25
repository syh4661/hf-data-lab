"""Profile registry for built-in datasets."""

from __future__ import annotations

from hf_data_lab.profile import DatasetProfile
from hf_data_lab.profiles import TREX_PROFILE

_PROFILES: dict[str, DatasetProfile] = {
    TREX_PROFILE.key: TREX_PROFILE,
}


def list_profiles() -> tuple[DatasetProfile, ...]:
    """Return built-in profiles sorted by key."""

    return tuple(_PROFILES[key] for key in sorted(_PROFILES))


def get_profile(key: str) -> DatasetProfile:
    """Look up a built-in profile by key."""

    try:
        return _PROFILES[key]
    except KeyError as exc:
        available = ", ".join(sorted(_PROFILES))
        msg = f"Unknown profile {key!r}. Available profiles: {available}"
        raise ValueError(msg) from exc
