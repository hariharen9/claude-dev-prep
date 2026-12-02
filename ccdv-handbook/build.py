#!/usr/bin/env python3
"""Rebuild index.html from the sources in src/ (cross-platform, stdlib only)."""
import pathlib

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"


def build() -> int:
    md = (SRC / "handbook.md").read_text(encoding="utf-8")
    mock = (SRC / "mock-exam.md").read_text(encoding="utf-8")
    js = (SRC / "marked.min.js").read_text(encoding="utf-8")
    tpl = (SRC / "template.html").read_text(encoding="utf-8")
    for name, content in (("handbook.md", md), ("mock-exam.md", mock)):
        assert "</script>" not in content, f"{name} must not contain </script>"
    assert "<!--MARKDOWN-->" in tpl and "<!--MOCKDOWN-->" in tpl
    out = (
        tpl.replace("<!--MARKDOWN-->", md)
        .replace("<!--MOCKDOWN-->", mock)
        .replace("/* MARKED_JS */", js)
    )
    (ROOT / "index.html").write_text(out, encoding="utf-8", newline="\n")
    return len(out)


if __name__ == "__main__":
    n = build()
    print(f"Built index.html ({n:,} bytes)")
