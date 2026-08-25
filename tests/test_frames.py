"""Library tests for frames loading and composition."""

from __future__ import annotations

import pytest

from operational_fiction import Frame, FrameNotFoundError, apply, load_frames

EXPECTED_FRAMES = {
    "pack",
    "pod",
    "troop",
    "playground",
    "training-exercise",
    "night-watch",
    "hive",
    "roost",
    "conspiracy",
    "murder",
}

PACK_FIRST_SENTENCE = "You are running with a pack, not a committee."
POD_FIRST_SENTENCE = "You move with a pod: signal early, signal small."


def test_loads_all_ten_frames():
    frames = load_frames()
    assert set(frames) == EXPECTED_FRAMES
    assert len(frames) == 10


@pytest.mark.parametrize("name", sorted(EXPECTED_FRAMES))
def test_every_frame_has_required_fields(name):
    frame = load_frames()[name]
    assert isinstance(frame, Frame)
    assert frame.lens
    assert 3 <= frame.augmentation_sentences <= 6
    assert len(frame.attend) >= 2
    assert len(frame.ignore) >= 2


def test_lens_is_one_line():
    for frame in load_frames().values():
        assert "\n" not in frame.lens


def test_apply_contains_base_and_augmentation():
    output = apply("pack", "You are a helpful assistant.")
    assert "You are a helpful assistant." in output
    assert PACK_FIRST_SENTENCE in output


def test_apply_contains_frame_name_and_attend_ignore():
    frames = load_frames()
    output = apply("pack", "You are a helpful assistant.")
    assert "Operational frame: pack" in output
    assert frames["pack"].attend[0] in output
    assert frames["pack"].ignore[0] in output


def test_apply_deterministic():
    assert apply("pack", "x") == apply("pack", "x")


def test_apply_empty_base_still_framed():
    output = apply("pod", "")
    assert POD_FIRST_SENTENCE in output
    assert output.lstrip().startswith("---")


def test_unknown_frame_raises_cleanly():
    with pytest.raises(FrameNotFoundError):
        apply("kennel", "x")


def test_unknown_frame_message_names_alternatives():
    with pytest.raises(FrameNotFoundError) as excinfo:
        apply("kennel", "x")
    message = str(excinfo.value)
    assert "unknown frame 'kennel'" in message
    for name in EXPECTED_FRAMES:
        assert name in message


@pytest.mark.parametrize("name", sorted(EXPECTED_FRAMES))
def test_apply_all_frames_parametrized(name):
    output = apply(name, "You are a helpful assistant.")
    assert f"Operational frame: {name}" in output
