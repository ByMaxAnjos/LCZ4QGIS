#!/usr/bin/env python3
"""Regenerate docs/ALGORITHMS.md from lcz4qgis/docs.py and lcz4qgis/specs.py."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lcz4qgis"))

import docs  # noqa: E402
import specs  # noqa: E402


def main():
    out = ROOT / "docs" / "ALGORITHMS.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(docs.render_markdown(specs.SPECS), encoding="utf-8")
    print("wrote %s (%d tools)" % (out.relative_to(ROOT), len(specs.SPECS)))


if __name__ == "__main__":
    main()
