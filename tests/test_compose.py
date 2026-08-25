"""Library tests for frame composition."""

from __future__ import annotations

import pytest

from operational_fiction import (
    Frame,
    FrameNotFoundError,
    apply,
    compose,
    compose_frames,
    load_frames,
)

PACK_FIRST_SENTENCE = "You are running with a pack, not a committee."
NIGHT_WATCH_FIRST_SENTENCE = "You have the watch."


def _frame(name: str, attend: tuple[str, ...], ignore: tuple[str, ...]) -> Frame:
    return Frame(
        name=name,
        collective_noun=name,
        lens=f"{name} lens.",
        augmentation=f"{name} augmentation. Second sentence.",
        attend=attend,
        ignore=ignore,
    )


def test_compose_returns_a_valid_frame():
    composition = compose("pack+murder")
    frame = composition.frame
    assert isinstance(frame, Frame)
    assert frame.name == "pack+murder"
    assert frame.collective_noun == "pack-murder"
    assert frame.attend and frame.ignore


def test_compose_attend_intersects_on_shared_quarry():
    composition = compose("pack+murder")
    assert len(composition.frame.attend) == 1
    assert composition.frame.attend[0].startswith("shared quarry:")
    assert not composition.attends_nothing


def test_compose_attend_intersection_can_be_empty():
    composition = compose("pack+night-watch")
    assert composition.frame.attend == ()
    assert composition.attends_nothing


def test_compose_ignore_unions_both_sides():
    frames = load_frames()
    composition = compose("pack+pod")
    expected = tuple(frames["pack"].ignore) + tuple(frames["pod"].ignore)
    assert composition.frame.ignore == expected


def test_compose_ignore_union_dedupes_on_key():
    a = _frame("a", ("x: a",), ("receipts: cold", "chatter"))
    b = _frame("b", ("x: b",), ("receipts: warm", "noise"))
    composed = compose_frames(a, b).frame
    assert composed.ignore == ("receipts: cold", "chatter", "noise")


def test_compose_merges_both_augmentations():
    composition = compose("pack+night-watch")
    augmentation = composition.frame.augmentation
    assert PACK_FIRST_SENTENCE in augmentation
    assert NIGHT_WATCH_FIRST_SENTENCE in augmentation


def test_compose_lens_joins_both_lenses():
    frames = load_frames()
    composition = compose("pack+pod")
    assert frames["pack"].lens in composition.frame.lens
    assert frames["pod"].lens in composition.frame.lens
    assert " + " in composition.frame.lens


def test_compose_flags_attend_ignore_conflict():
    a = _frame("a", ("the count: every bird",), ("noise",))
    b = _frame("b", ("pings",), ("the count: only at dawn", "chatter"))
    conflicts = compose_frames(a, b).conflicts
    assert len(conflicts) == 1
    assert conflicts[0].key == "the count"
    assert conflicts[0].attend_frame == "a"
    assert conflicts[0].ignore_frame == "b"
    assert "the count" in str(conflicts[0])


def test_compose_flags_conflict_in_both_directions():
    a = _frame("a", ("receipts: cold",), ("drift",))
    b = _frame("b", ("drift: fine",), ("receipts: warm",))
    conflicts = compose_frames(a, b).conflicts
    assert {(c.attend_frame, c.key) for c in conflicts} == {("a", "receipts"), ("b", "drift")}


def test_compose_compatible_shipped_frames_have_no_conflicts():
    assert compose("pack+murder").conflicts == ()
    assert compose("pack+night-watch").conflicts == ()


def test_compose_is_associative_across_three_frames():
    a = _frame("a", ("x: 1", "y: 1"), ("n1",))
    b = _frame("b", ("x: 2", "z: 2"), ("n2",))
    c = _frame("c", ("x: 3", "w: 3"), ("n3",))

    pairwise = compose_frames(compose_frames(a, b).frame, c).frame
    triple = compose("a+b+c", frames={"a": a, "b": b, "c": c}).frame

    assert pairwise.attend == triple.attend == ("x: 1",)
    assert pairwise.ignore == triple.ignore == ("n1", "n2", "n3")
    assert triple.name == "a+b+c"


def test_compose_rejects_bad_spec():
    for bad in ("pack", "pack+", "+pack", "pack++pod", ""):
        with pytest.raises(ValueError):
            compose(bad)


def test_compose_unknown_frame_raises_cleanly():
    with pytest.raises(FrameNotFoundError):
        compose("pack+kennel")


def test_composed_frame_can_be_applied():
    composition = compose("pack+murder")
    frames = load_frames()
    frames[composition.frame.name] = composition.frame
    output = apply("pack+murder", "You are a helpful assistant.", frames=frames)
    assert "Operational frame: pack+murder" in output
    assert "shared quarry" in output
