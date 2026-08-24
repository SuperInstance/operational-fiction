"""Operational framing modules: the fiction you run an agent under is operational architecture."""

from operational_fiction.frames import Frame, FrameNotFoundError, apply, load_frames

__version__ = "0.1.0"

__all__ = ["Frame", "FrameNotFoundError", "load_frames", "apply", "__version__"]
