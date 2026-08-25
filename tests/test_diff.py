"""Library tests for frame diffing."""

from __future__ import annotations

from operational_fiction import Frame, diff_frames, load_frames


def _frame(name: str, attend: tuple[str, ...], ignore: tuple[str, ...]) -> Frame:
    return Frame(
        name=name,
        collective_noun=name,
        lens=f"{name} lens.",
        augmentation="One. Two. Three.",
        attend=attend,
        ignore=ignore,
    )


def test_diff_of_frame_with_itself_is_identical():
    frames = load_frames()
    result = diff_frames(frames["pack"], frames["pack"])
    assert result.identical
    assert result.attend_shared == frames["pack"].attend
    assert result.attend_a_only == () and result.attend_b_only == ()
    assert result.ignore_a_only == () and result.ignore_b_only == ()


def test_diff_pack_pod_attend_nothing_shared():
    frames = load_frames()
    result = diff_frames(frames["pack"], frames["pod"])
    assert result.attend_shared == ()
    assert len(result.attend_a_only) == len(frames["pack"].attend)
    assert len(result.attend_b_only) == len(frames["pod"].attend)


def test_diff_pack_murder_share_the_quarry():
    frames = load_frames()
    result = diff_frames(frames["pack"], frames["murder"])
    assert len(result.attend_shared) == 1
    assert result.attend_shared[0].startswith("shared quarry:")
    assert "shared quarry" not in " ".join(result.attend_a_only)


def test_diff_counts_partition_each_side():
    frames = load_frames()
    result = diff_frames(frames["pack"], frames["night-watch"])
    for section in ("attend", "ignore"):
        shared = getattr(result, f"{section}_shared")
        a_only = getattr(result, f"{section}_a_only")
        b_only = getattr(result, f"{section}_b_only")
        a_items = getattr(frames["pack"], section)
        b_items = getattr(frames["night-watch"], section)
        assert len(shared) + len(a_only) == len(a_items)
        assert len(shared) + len(b_only) == len(b_items)


def test_diff_is_symmetric_when_frames_swap():
    from operational_fiction.frames import _item_key

    frames = load_frames()
    forward = diff_frames(frames["pack"], frames["murder"])
    backward = diff_frames(frames["murder"], frames["pack"])
    assert forward.attend_a_only == backward.attend_b_only
    assert forward.attend_b_only == backward.attend_a_only
    shared_keys = {_item_key(item) for item in forward.attend_shared}
    assert shared_keys == {_item_key(item) for item in backward.attend_shared}


def test_diff_matches_on_key_not_wording():
    a = _frame("a", ("receipts: kept cold", "drift"), ("chatter",))
    b = _frame("b", ("receipts: kept warm", "pings"), ("noise",))
    result = diff_frames(a, b)
    assert result.attend_shared == ("receipts: kept cold",)
    assert result.attend_a_only == ("drift",)
    assert result.attend_b_only == ("pings",)
    assert result.ignore_shared == ()
