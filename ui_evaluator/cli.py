"""CLI entrypoint for Agent-Ready Design System & UI Quality Evaluator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Optional

from .auditor import audit_ui_source
from .contrast import evaluate_wcag
from .mcp_server import UiQualityMcpServer


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ui-evaluator",
        description="Evaluate WCAG 2.1 contrast, audit TSX/HTML UI quality, or run the MCP server.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    contrast_cmd = sub.add_parser("contrast", help="Check WCAG 2.1 contrast ratio between two hex colors.")
    contrast_cmd.add_argument("--fg", required=True, help="Foreground hex color.")
    contrast_cmd.add_argument("--bg", required=True, help="Background hex color.")

    audit_cmd = sub.add_parser("audit", help="Audit a TSX or HTML file for UI quality and accessibility.")
    audit_cmd.add_argument("file", help="Path to a .tsx or .html file.")

    sub.add_parser("serve", help="Run the stdio JSON-RPC 2.0 MCP server.")

    args = parser.parse_args(argv)
    if args.command == "contrast":
        res = evaluate_wcag(args.fg, args.bg)
        print(json.dumps(res.to_dict(), indent=2))
        return 0 if res.aa_normal else 1

    if args.command == "audit":
        path = Path(args.file)
        report = audit_ui_source(path.read_text(encoding="utf-8"), filename=str(path))
        print(json.dumps(report.to_dict(), indent=2))
        return 0 if report.score >= 80 else 1

    if args.command == "serve":
        UiQualityMcpServer().serve_stdio()
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
