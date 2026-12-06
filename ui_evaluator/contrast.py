"""WCAG 2.1 relative luminance and contrast ratio calculator."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Tuple

HEX_RE = re.compile(r"^#?(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


@dataclass(frozen=True)
class ContrastResult:
    foreground: str
    background: str
    ratio: float
    aa_normal: bool
    aa_large: bool
    aaa_normal: bool

    def to_dict(self) -> dict:
        return asdict(self)


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert a 3-digit or 6-digit hex color string to an (R, G, B) tuple."""
    if not HEX_RE.match(hex_color.strip()):
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    clean = hex_color.strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(ch * 2 for ch in clean)
    return int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16)


def _linearize(channel: int) -> float:
    srgb = channel / 255.0
    return srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance (0.0 to 1.0) for a hex color."""
    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * _linearize(r) + 0.7152 * _linearize(g) + 0.0722 * _linearize(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between foreground and background hex colors."""
    l1 = relative_luminance(fg_hex)
    l2 = relative_luminance(bg_hex)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def evaluate_wcag(fg_hex: str, bg_hex: str) -> ContrastResult:
    """Evaluate foreground/background hex pair against WCAG 2.1 AA and AAA thresholds."""
    ratio = contrast_ratio(fg_hex, bg_hex)
    return ContrastResult(
        foreground=fg_hex,
        background=bg_hex,
        ratio=ratio,
        aa_normal=ratio >= 4.5,
        aa_large=ratio >= 3.0,
        aaa_normal=ratio >= 7.0,
    )
