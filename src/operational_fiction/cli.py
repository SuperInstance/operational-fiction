"""Command-line interface: opf list / show / apply."""

from __future__ import annotations

import argparse
import sys

from operational_fiction.frames import FrameNotFoundError, _frames_dir, apply, load_frames

_APPLY_STDIN_HINT = (
    "opf apply FRAME < base.txt  — reads the base system prompt on stdin"
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="opf",
        description="Operational frames: the fiction you run an agent under is operational architecture.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)

    subcommands.add_parser("list", help="list the available frames")

    show = subcommands.add_parser("show", help="print a frame in full")
    show.add_argument("frame", help="frame name, e.g. pack")

    apply_command = subcommands.add_parser(
        "apply", help="frame a base system prompt read from stdin"
    )
    apply_command.add_argument("frame", help="frame name, e.g. pack")

    return parser


def _run_list() -> int:
    frames = load_frames()
    directory = _frames_dir()
    print(f"{len(frames)} frames loaded from {directory}")
    for frame in frames.values():
        print(f"{frame.name:<20} {frame.lens}")
    return 0


def _run_show(name: str) -> int:
    frames = load_frames()
    try:
        frame = frames[name]
    except KeyError:
        print(f"error: {FrameNotFoundError(name, frames.keys())}", file=sys.stderr)
        return 1

    print(f"name: {frame.name}")
    print(f"lens: {frame.lens}")
    print()
    print(frame.augmentation.strip())
    print()
    print("attend:")
    for item in frame.attend:
        print(f"- {item}")
    print("ignore:")
    for item in frame.ignore:
        print(f"- {item}")
    return 0


def _run_apply(name: str) -> int:
    if sys.stdin.isatty():
        print(_APPLY_STDIN_HINT, file=sys.stderr)
        return 2

    base_system_prompt = sys.stdin.read()
    try:
        framed = apply(name, base_system_prompt)
    except FrameNotFoundError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    sys.stdout.write(framed)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        return _run_list()
    if args.command == "show":
        return _run_show(args.frame)
    if args.command == "apply":
        return _run_apply(args.frame)

    parser.error(f"unknown command {args.command!r}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
