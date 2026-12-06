"""Static TSX/HTML UI quality auditor for design tokens, accessibility, and anti-AI-slop."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import List


HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
VAR_TOKEN_RE = re.compile(r"var\(--[a-zA-Z0-9_-]+")
IMG_TAG_RE = re.compile(r"<img\b([^>]*)/?>", re.IGNORECASE)
ICON_BUTTON_RE = re.compile(r"<button\b([^>]*)>\s*<(?:svg|icon|i)\b[^>]*>.*?</button>", re.IGNORECASE | re.DOTALL)
HEADING_RE = re.compile(r"<h([1-6])\b", re.IGNORECASE)

AI_SLOP_PHRASES = (
    "unlock the power of",
    "revolutionize your workflow",
    "delve into",
    "seamlessly elevate",
    "next-generation ai-powered",
    "supercharge your productivity",
)


@dataclass(frozen=True)
class UiIssue:
    rule_id: str
    severity: str
    line: int
    message: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class UiAuditReport:
    filename: str
    score: int
    issues: List[UiIssue]

    def to_dict(self) -> dict:
        return {
            "filename": self.filename,
            "score": self.score,
            "issue_count": len(self.issues),
            "issues": [i.to_dict() for i in self.issues],
        }


def audit_ui_source(source: str, filename: str = "<memory>.tsx") -> UiAuditReport:
    """Audit TSX/HTML source code for token bypasses, accessibility gaps, and AI-slop clichés."""
    issues: List[UiIssue] = []
    lines = source.splitlines()

    for idx, line in enumerate(lines, start=1):
        # 1. Hardcoded hex colors outside var(--token, #fallback)
        if HEX_COLOR_RE.search(line) and not VAR_TOKEN_RE.search(line):
            issues.append(
                UiIssue(
                    rule_id="design-token-hardcoded-hex",
                    severity="warning",
                    line=idx,
                    message="Hardcoded hex color bypasses CSS design tokens; use 'var(--token-name)'.",
                )
            )

        # 2. <img> without alt attribute
        for match in IMG_TAG_RE.finditer(line):
            attrs = match.group(1)
            if not re.search(r"\balt\s*=", attrs, re.IGNORECASE):
                issues.append(
                    UiIssue(
                        rule_id="a11y-img-missing-alt",
                        severity="error",
                        line=idx,
                        message="<img> element is missing an accessible 'alt' attribute.",
                    )
                )

        # 3. Anti-AI-slop cliché copy detection
        lower_line = line.lower()
        for phrase in AI_SLOP_PHRASES:
            if phrase in lower_line:
                issues.append(
                    UiIssue(
                        rule_id="anti-ai-slop-copy",
                        severity="warning",
                        line=idx,
                        message=f"Generic AI-slop phrase detected: '{phrase}'. Use concrete, product-specific copy.",
                    )
                )

    # 4. Icon-only <button> without aria-label
    for match in ICON_BUTTON_RE.finditer(source):
        attrs = match.group(1)
        if not re.search(r"\baria-label\s*=", attrs, re.IGNORECASE):
            line_num = source[: match.start()].count("\n") + 1
            issues.append(
                UiIssue(
                    rule_id="a11y-button-missing-aria-label",
                    severity="error",
                    line=line_num,
                    message="Icon-only <button> is missing an 'aria-label' attribute.",
                )
            )

    # 5. Heading hierarchy skips (e.g., h1 -> h3)
    prev_level = 0
    for match in HEADING_RE.finditer(source):
        level = int(match.group(1))
        if prev_level and level > prev_level + 1:
            line_num = source[: match.start()].count("\n") + 1
            issues.append(
                UiIssue(
                    rule_id="a11y-heading-hierarchy-skip",
                    severity="warning",
                    line=line_num,
                    message=f"Heading level skipped from <h{prev_level}> to <h{level}>.",
                )
            )
        prev_level = level

    penalty = sum(15 if i.severity == "error" else 7 for i in issues)
    return UiAuditReport(
        filename=filename,
        score=max(0, 100 - penalty),
        issues=issues,
    )
