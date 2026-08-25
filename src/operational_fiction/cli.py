"""Command-line interface: opf list / show / apply / diff / compose."""

from __future__ import annotations

import argparse
import sys

from operational_fiction.frames import (
    FrameNotFoundError,
    _frames_dir,
    apply,
    compose,
    diff_frames,
    load_frames,
)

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

    diff_command = subcommands.add_parser(
        "diff", help="show the io_filter differences between two frames"
    )
    diff_command.add_argument("frame_a", help="first frame, e.g. pack")
    diff_command.add_argument("frame_b", help="second frame, e.g. pod")

    compose_command = subcommands.add_parser(
        "compose",
        help="merge frames into one combined frame (attend intersected, ignore unioned)",
    )
    compose_command.add_argument(
        "spec", help="frames joined by '+', e.g. pack+murder — warns on conflicting lenses"
    )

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


def _run_diff(name_a: str, name_b: str) -> int:
    frames = load_frames()
    missing = [name for name in (name_a, name_b) if name not in frames]
    if missing:
        print(f"error: {FrameNotFoundError(missing[0], frames.keys())}", file=sys.stderr)
        return 1

    result = diff_frames(frames[name_a], frames[name_b])

    print(f"diff: {name_a} vs {name_b}")
    print()
    label_width = max(len(name_a), len(name_b)) + 1
    print(f"{name_a + ':':<{label_width}} {result.frame_a.lens}")
    print(f"{name_b + ':':<{label_width}} {result.frame_b.lens}")
    print()

    sections = (
        ("attend", result.attend_shared, result.attend_a_only, result.attend_b_only),
        ("ignore", result.ignore_shared, result.ignore_a_only, result.ignore_b_only),
    )
    for title, shared, a_only, b_only in sections:
        print(f"{title} (shared {len(shared)})")
        if not a_only and not b_only:
            print("  (no differences)")
        else:
            left = [f"- {item}" for item in a_only]
            right = [f"+ {item}" for item in b_only]
            left_width = max([len(f"{name_a} only:")] + [len(line) for line in left])
            print(f"  {name_a + ' only:':<{left_width}}  |  {name_b} only:")
            for index in range(max(len(left), len(right))):
                left_line = left[index] if index < len(left) else ""
                right_line = right[index] if index < len(right) else ""
                print(f"  {left_line:<{left_width}}  |  {right_line}")
        print()
    return 0


def _run_compose(spec: str) -> int:
    try:
        composition = compose(spec)
    except FrameNotFoundError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if composition.attends_nothing:
        print(
            f"warning: {composition.frame.name} share no attend items "
            "— the composed frame attends to nothing",
            file=sys.stderr,
        )
    for conflict in composition.conflicts:
        print(f"warning: {conflict}", file=sys.stderr)

    frame = composition.frame
    print(f"name: {frame.name}")
    print(f"lens: {frame.lens}")
    print()
    print(frame.augmentation.strip())
    print()
    print("attend:")
    if frame.attend:
        for item in frame.attend:
            print(f"- {item}")
    else:
        print("- (none — the frames share no attend items)")
    print("ignore:")
    for item in frame.ignore:
        print(f"- {item}")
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
    if args.command == "diff":
        return _run_diff(args.frame_a, args.frame_b)
    if args.command == "compose":
        return _run_compose(args.spec)

    parser.error(f"unknown command {args.command!r}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
