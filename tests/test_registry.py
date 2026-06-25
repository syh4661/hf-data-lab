from __future__ import annotations

from hf_data_lab.registry import get_profile, list_profiles


def test_trex_profile_is_registered() -> None:
    profile = get_profile("trex")

    assert profile.dataset_id == "zekaiwang/trex_dataset"
    assert profile.metadata_config == "episodes"
    assert profile.sample_config == "frames"


def test_list_profiles_is_sorted_tuple() -> None:
    profiles = list_profiles()

    assert isinstance(profiles, tuple)
    assert [profile.key for profile in profiles] == sorted(profile.key for profile in profiles)
