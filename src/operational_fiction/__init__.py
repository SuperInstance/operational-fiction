"""Operational framing modules: the fiction you run an agent under is operational architecture."""

from operational_fiction.frames import (
    Composition,
    Frame,
    FrameDiff,
    FrameNotFoundError,
    LensConflict,
    apply,
    compose,
    compose_frames,
    diff_frames,
    load_frames,
)

__version__ = "0.2.1"

__all__ = [
    "Composition",
    "Frame",
    "FrameDiff",
    "FrameNotFoundError",
    "LensConflict",
    "load_frames",
    "apply",
    "diff_frames",
    "compose_frames",
    "compose",
    "__version__",
]
