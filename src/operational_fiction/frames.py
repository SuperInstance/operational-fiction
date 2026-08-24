"""Load and apply operational frames."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml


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
