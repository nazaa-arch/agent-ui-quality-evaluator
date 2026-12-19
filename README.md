# Agent-Ready Design System & UI Quality Evaluator

[![CI](https://github.com/nazaa-arch/agent-ui-quality-evaluator/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/agent-ui-quality-evaluator/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

TypeScript/Next.js & Python UI quality evaluator and MCP server enforcing design tokens, WCAG contrast ratios, and anti-AI-slop accessibility audits.

Evaluator kualitas UI & server MCP (TypeScript/Next.js + Python) untuk memastikan penggunaan *design tokens*, rasio kontras WCAG 2.1, aksesibilitas HTML/TSX, dan pencegahan teks klise *AI-slop*.

## Features / Fitur Utama

- **WCAG 2.1 Contrast Calculator (`ui_evaluator/contrast.py`)**:
  - Menghitung *relative luminance* dan rasio kontras warna hex untuk kepatuhan AA Normal (`>= 4.5`), AA Large (`>= 3.0`), dan AAA (`>= 7.0`).
- **Static TSX/HTML UI Auditor (`ui_evaluator/auditor.py`)**:
  - Mendeteksi hardcoded hex color yang melewati design tokens (`var(--...)`).
  - Mendeteksi tag `<img>` tanpa atribut `alt` dan icon-only `<button>` tanpa `aria-label`.
  - Mendeteksi lompatan hierarki heading (`h1` langsung ke `h3`/`h4`).
  - Mendeteksi frasa klise AI-slop generik (*"Unlock the power of"*, *"Revolutionize your workflow"*, *"Delve into"*, dll.).
- **Stdio JSON-RPC 2.0 MCP Server (`ui_evaluator/mcp_server.py`)**:
  - Mengekspos tool `check_contrast` dan `audit_ui_code`.
- **Next.js 15 Dashboard & API Route (`src/`)**:
  - Dashboard kualitas UI dan endpoint `POST /api/evaluate`.

## Installation & Usage / Instalasi & Penggunaan

```bash
git clone https://github.com/nazaa-arch/agent-ui-quality-evaluator.git
cd agent-ui-quality-evaluator

# Cek rasio kontras WCAG 2.1
python -m ui_evaluator.cli contrast --fg "#0f172a" --bg "#ffffff"

# Audit file TSX/HTML
python -m ui_evaluator.cli audit src/app/page.tsx

# Jalankan MCP stdio server
python -m ui_evaluator.cli serve
```

## Running Tests / Menjalankan Tes

```bash
python -m unittest discover -s tests -v
```

## License

MIT License — Copyright (c) 2026 Muhammad Naza Firmansyah
