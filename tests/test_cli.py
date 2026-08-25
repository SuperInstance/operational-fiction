"""CLI tests for opf list / show / apply / diff / compose."""

from __future__ import annotations

import io
import textwrap

from operational_fiction import cli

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


def test_list_shows_all_frames(capsys):
    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
    assert "10 frames loaded" in out
    for name in EXPECTED_FRAMES:
        assert name in out


def test_show_playground(capsys):
    assert cli.main(["show", "playground"]) == 0
    out = capsys.readouterr().out
    assert "A playground has no scoreboard" in out


def test_show_unknown_frame_exits_1(capsys):
    assert cli.main(["show", "kennel"]) == 1
    err = capsys.readouterr().err
    assert "unknown frame" in err


def test_apply_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("base prompt"))
    assert cli.main(["apply", "pack"]) == 0
    out = capsys.readouterr().out
    assert "base prompt" in out
    assert "Operational frame: pack" in out


# --- diff ---


def test_diff_pack_pod_renders_both_sides(capsys):
    assert cli.main(["diff", "pack", "pod"]) == 0
    out = capsys.readouterr().out
    assert "diff: pack vs pod" in out
    assert "attend (shared 0)" in out
    assert "- shared quarry: the one goal the whole pack is pulling toward" in out
    assert "+ small directional signals — intent stated before action" in out
    assert "pack only:" in out and "pod only:" in out


def test_diff_shows_both_lenses_for_context(capsys):
    assert cli.main(["diff", "pack", "pod"]) == 0
    out = capsys.readouterr().out
    assert "A pack runs on a scent line" in out
    assert "A pod navigates by echolocation" in out


def test_diff_identical_frames_reports_no_differences(capsys):
    assert cli.main(["diff", "pack", "pack"]) == 0
    out = capsys.readouterr().out
    assert "attend (shared 3)" in out
    assert "(no differences)" in out


def test_diff_unknown_frame_exits_1(capsys):
    assert cli.main(["diff", "pack", "kennel"]) == 1
    err = capsys.readouterr().err
    assert "unknown frame 'kennel'" in err


# --- compose ---


def test_compose_pack_night_watch_renders_merged_frame(capsys):
    assert cli.main(["compose", "pack+night-watch"]) == 0
    captured = capsys.readouterr()
    out = captured.out
    assert "name: pack+night-watch" in out
    assert "lens:" in out
    assert "You are running with a pack, not a committee." in out
    assert "You have the watch." in out
    assert "- (none — the frames share no attend items)" in out
    for item in ("turf and credit", "noise, chatter, speculation"):
        assert f"- {item}" in out


def test_compose_warns_when_attend_intersection_is_empty(capsys):
    assert cli.main(["compose", "pack+night-watch"]) == 0
    err = capsys.readouterr().err
    assert "warning: pack+night-watch share no attend items" in err


def test_compose_pack_murder_keeps_shared_quarry(capsys):
    assert cli.main(["compose", "pack+murder"]) == 0
    captured = capsys.readouterr()
    assert "- shared quarry: the one goal the whole pack is pulling toward" in captured.out
    assert captured.err == ""


def test_compose_conflict_warning_goes_to_stderr(tmp_path, monkeypatch, capsys):
    frames_dir = tmp_path / "frames"
    frames_dir.mkdir()
    (frames_dir / "a.yaml").write_text(
        textwrap.dedent(
            """\
            name: a
            collective_noun: a
            lens: "a lens."
            augmentation: |
              One. Two. Three.
            io_filter:
              attend:
                - "the count: every bird"
              ignore:
                - "noise"
            """
        ),
        encoding="utf-8",
    )
    (frames_dir / "b.yaml").write_text(
        textwrap.dedent(
            """\
            name: b
            collective_noun: b
            lens: "b lens."
            augmentation: |
              One. Two. Three.
            io_filter:
              attend:
                - "receipts"
              ignore:
                - "the count: only at dawn"
            """
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("OPF_FRAMES_DIR", str(frames_dir))

    assert cli.main(["compose", "a+b"]) == 0
    err = capsys.readouterr().err
    assert "warning: lens conflict on 'the count'" in err
    assert "a attends to it, b ignores it" in err


def test_compose_bad_spec_exits_2(capsys):
    assert cli.main(["compose", "packpod"]) == 2
    err = capsys.readouterr().err
    assert "expected a FRAME+FRAME spec" in err


def test_compose_unknown_member_exits_1(capsys):
    assert cli.main(["compose", "pack+kennel"]) == 1
    err = capsys.readouterr().err
    assert "unknown frame 'kennel'" in err
