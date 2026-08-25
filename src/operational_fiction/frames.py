"""Load and apply operational frames."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml


def _item_key(item: str) -> str:
    """Identity of an io_filter item: the head before the first colon, else all.

    ``"shared quarry: the one goal…"`` and ``"shared quarry: what the murder
    circles"`` share the key ``"shared quarry"`` — they name the same channel.
    """
    head = item.split(":", 1)[0]
    return head.strip().lower()


def _key_map(items: tuple[str, ...]) -> dict[str, str]:
    """Map each item's key to its wording, preserving first occurrence order."""
    mapping: dict[str, str] = {}
    for item in items:
        mapping.setdefault(_item_key(item), item)
    return mapping


@dataclass(frozen=True)
class Frame:
    """One operational frame: a lens, an augmentation, and an I/O filter."""

    name: str
    collective_noun: str
    lens: str
    augmentation: str
    attend: tuple[str, ...]
    ignore: tuple[str, ...]

    @property
    def augmentation_sentences(self) -> int:
        """Count sentences in the augmentation by splitting on `. `, then `.`."""
        text = self.augmentation.strip()
        if not text:
            return 0
        parts = text.replace(". ", ".").split(".")
        return sum(1 for part in parts if part.strip())


class FrameNotFoundError(KeyError):
    """Raised when a frame name is not in the loaded set."""

    def __init__(self, name: str, available: Iterable[str] = ()) -> None:
        self.frame_name = name
        self.available = tuple(available)
        super().__init__(name)

    def __str__(self) -> str:
        listing = ", ".join(self.available)
        return (
            f"unknown frame '{self.frame_name}' "
            f"— available frames: {listing}"
        )


def _frames_dir() -> Path:
    """Resolve the frames directory: env override, repo root, then package-local."""
    tried = []

    env_dir = os.environ.get("OPF_FRAMES_DIR")
    if env_dir:
        candidate = Path(env_dir)
        tried.append(candidate)
        if candidate.is_dir():
            return candidate

    repo_frames = Path(__file__).resolve().parents[2] / "frames"
    tried.append(repo_frames)
    if repo_frames.is_dir():
        return repo_frames

    local_frames = Path(__file__).parent / "frames"
    tried.append(local_frames)
    if local_frames.is_dir():
        return local_frames

    raise FileNotFoundError(
        "could not find a frames directory; tried: "
        + ", ".join(str(p) for p in tried)
    )


def load_frames(frames_dir: Path | None = None) -> dict[str, Frame]:
    """Load every ``*.yaml`` frame in the directory, sorted by filename."""
    directory = Path(frames_dir) if frames_dir is not None else _frames_dir()

    frames: dict[str, Frame] = {}
    for path in sorted(directory.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"{path.name}: frame file must contain a mapping")

        for key in ("name", "collective_noun", "lens", "augmentation"):
            if key not in data:
                raise ValueError(f"{path.name}: missing required key '{key}'")

        io_filter = data.get("io_filter")
        if not isinstance(io_filter, dict):
            raise ValueError(f"{path.name}: missing required key 'io_filter'")
        for key in ("attend", "ignore"):
            if key not in io_filter:
                raise ValueError(f"{path.name}: missing required key 'io_filter.{key}'")

        frame = Frame(
            name=data["name"],
            collective_noun=data["collective_noun"],
            lens=data["lens"],
            augmentation=data["augmentation"].rstrip(),
            attend=tuple(io_filter["attend"]),
            ignore=tuple(io_filter["ignore"]),
        )
        frames[frame.name] = frame

    return frames


@dataclass(frozen=True)
class FrameDiff:
    """The io_filter differences between two frames.

    Shared means the same key (the head before the colon); the shared wording
    shown is the first frame's.
    """

    frame_a: Frame
    frame_b: Frame
    attend_shared: tuple[str, ...]
    attend_a_only: tuple[str, ...]
    attend_b_only: tuple[str, ...]
    ignore_shared: tuple[str, ...]
    ignore_a_only: tuple[str, ...]
    ignore_b_only: tuple[str, ...]

    @property
    def identical(self) -> bool:
        """True when the two frames share their whole io_filter."""
        return not any(
            (self.attend_a_only, self.attend_b_only, self.ignore_a_only, self.ignore_b_only)
        )


def diff_frames(frame_a: Frame, frame_b: Frame) -> FrameDiff:
    """Diff the attend/ignore filters of two frames — what changes when you re-name the crew."""
    a_attend, b_attend = _key_map(frame_a.attend), _key_map(frame_b.attend)
    a_ignore, b_ignore = _key_map(frame_a.ignore), _key_map(frame_b.ignore)

    return FrameDiff(
        frame_a=frame_a,
        frame_b=frame_b,
        attend_shared=tuple(w for k, w in a_attend.items() if k in b_attend),
        attend_a_only=tuple(w for k, w in a_attend.items() if k not in b_attend),
        attend_b_only=tuple(w for k, w in b_attend.items() if k not in a_attend),
        ignore_shared=tuple(w for k, w in a_ignore.items() if k in b_ignore),
        ignore_a_only=tuple(w for k, w in a_ignore.items() if k not in b_ignore),
        ignore_b_only=tuple(w for k, w in b_ignore.items() if k not in a_ignore),
    )


@dataclass(frozen=True)
class LensConflict:
    """One channel one frame attends to and the other ignores."""

    key: str
    attend_frame: str
    ignore_frame: str

    def __str__(self) -> str:
        return (
            f"lens conflict on '{self.key}': {self.attend_frame} "
            f"attends to it, {self.ignore_frame} ignores it"
        )


@dataclass(frozen=True)
class Composition:
    """The result of composing frames: a merged frame plus its warnings."""

    frame: Frame
    conflicts: tuple[LensConflict, ...] = ()

    @property
    def attends_nothing(self) -> bool:
        """True when no attend item survived the intersection."""
        return not self.frame.attend


def compose_frames(frame_a: Frame, frame_b: Frame) -> Composition:
    """Merge two frames: attend intersected by key, ignore unioned by key.

    A composed filter must satisfy both parents, so attention is the AND and
    ignores are the OR. The intersection keeps the first frame's wording;
    the union keeps the first frame's order. A channel one frame attends to
    and the other ignores is a lens conflict — returned, not raised.
    """
    a_attend, b_attend = _key_map(frame_a.attend), _key_map(frame_b.attend)
    a_ignore, b_ignore = _key_map(frame_a.ignore), _key_map(frame_b.ignore)

    conflicts: list[LensConflict] = [
        LensConflict(key, frame_a.name, frame_b.name)
        for key in a_attend
        if key in b_ignore
    ]
    conflicts += [
        LensConflict(key, frame_b.name, frame_a.name)
        for key in b_attend
        if key in a_ignore
    ]

    frame = Frame(
        name=f"{frame_a.name}+{frame_b.name}",
        collective_noun=f"{frame_a.collective_noun}-{frame_b.collective_noun}",
        lens=f"{frame_a.lens} + {frame_b.lens}",
        augmentation=f"{frame_a.augmentation.strip()}\n\n{frame_b.augmentation.strip()}",
        attend=tuple(wording for key, wording in a_attend.items() if key in b_attend),
        ignore=tuple(frame_a.ignore)
        + tuple(wording for key, wording in b_ignore.items() if key not in a_ignore),
    )
    return Composition(frame=frame, conflicts=tuple(conflicts))


def compose(spec: str, *, frames: dict[str, Frame] | None = None) -> Composition:
    """Compose frames named in a ``frameA+frameB`` spec (two or more).

    Composition folds left and is associative: attend intersects across every
    frame, ignore unions across every frame, warnings accumulate.
    """
    names = [part.strip() for part in spec.split("+")]
    if len(names) < 2 or not all(names):
        raise ValueError(f"expected a FRAME+FRAME spec like pack+pod, got {spec!r}")

    if frames is None:
        frames = load_frames()

    resolved: list[Frame] = []
    for name in names:
        if name not in frames:
            raise FrameNotFoundError(name, frames.keys())
        resolved.append(frames[name])

    result = compose_frames(resolved[0], resolved[1])
    for nxt in resolved[2:]:
        step = compose_frames(result.frame, nxt)
        result = Composition(frame=step.frame, conflicts=result.conflicts + step.conflicts)
    return result


def apply(
    frame_name: str,
    base_system_prompt: str,
    *,
    frames: dict[str, Frame] | None = None,
) -> str:
    """Compose a base system prompt under an operational frame."""
    if frames is None:
        frames = load_frames()
    try:
        frame = frames[frame_name]
    except KeyError:
        raise FrameNotFoundError(frame_name, frames.keys()) from None

    base = base_system_prompt.rstrip()
    augmentation = frame.augmentation.strip()
    attend_block = "\n".join(f"- {item}" for item in frame.attend)
    ignore_block = "\n".join(f"- {item}" for item in frame.ignore)

    return (
        f"{base}\n\n"
        "---\n\n"
        f"Operational frame: {frame.name} — {frame.lens}\n\n"
        f"{augmentation}\n\n"
        f"Attend to:\n{attend_block}\n\n"
        f"Ignore:\n{ignore_block}\n"
    )
