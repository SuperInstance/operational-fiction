"""CLI tests for opf list / show / apply."""

from __future__ import annotations

import io

from operational_fiction import cli

EXPECTED_FRAMES = {
    "pack",
    "pod",
    "troop",
    "playground",
    "training-exercise",
    "night-watch",
}


def test_list_shows_all_frames(capsys):
    assert cli.main(["list"]) == 0
    out = capsys.readouterr().out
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
