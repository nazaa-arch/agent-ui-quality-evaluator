"""Stdio JSON-RPC 2.0 MCP server for UI Quality Evaluator."""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, Optional, TextIO

from .auditor import audit_ui_source
from .contrast import evaluate_wcag


MCP_TOOLS = [
    {
        "name": "check_contrast",
        "description": "Compute WCAG 2.1 contrast ratio and AA/AAA pass status for foreground and background hex colors.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "foreground": {"type": "string", "description": "Foreground hex color (e.g. #0f172a)."},
                "background": {"type": "string", "description": "Background hex color (e.g. #ffffff)."},
            },
            "required": ["foreground", "background"],
        },
    },
    {
        "name": "audit_ui_code",
        "description": "Audit TSX/HTML UI source for hardcoded hex colors, accessibility issues, heading skips, and AI-slop copy.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "TSX or HTML source code."},
                "filename": {"type": "string", "description": "Optional filename label."},
            },
            "required": ["source"],
        },
    },
]


class UiQualityMcpServer:
    """Zero-dependency stdio JSON-RPC 2.0 MCP server for UI quality auditing."""

    def handle_request(self, request: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        req_id = request.get("id")
        method = request.get("method")
        params = request.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "agent-ui-quality-evaluator", "version": "1.0.0"},
                },
            }

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": MCP_TOOLS}}

        if method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            try:
                if name == "check_contrast":
                    res = evaluate_wcag(args["foreground"], args["background"]).to_dict()
                elif name == "audit_ui_code":
                    res = audit_ui_source(args["source"], args.get("filename", "<mcp>.tsx")).to_dict()
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": f"Unknown tool: {name}"},
                    }
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": json.dumps(res, indent=2)}]},
                }
            except (KeyError, ValueError) as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32602, "message": str(exc)},
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def serve_stdio(self, stdin: TextIO = sys.stdin, stdout: TextIO = sys.stdout) -> None:
        for raw_line in stdin:
            line = raw_line.strip()
            if not line:
                continue
            response = self.handle_request(json.loads(line))
            if response is not None:
                stdout.write(json.dumps(response) + "\n")
                stdout.flush()
