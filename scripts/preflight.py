#!/usr/bin/env python3
"""用 GitHub 官方 /markdown 接口渲染 README，做上线前预演。

本地 marked 渲染和 GitHub 真实渲染有两处不同：
  1. GitHub 会按白名单清洗 HTML（style、部分属性会被删）
  2. GitHub 会给图片自动加上 max-width / max-height 和 <a> 包裹

所以浮动、表格这类布局，必须以 GitHub 的返回为准。此脚本来做这件事。

用法：python3 scripts/preflight.py
输出：preflight.html（与线上渲染一致，可直接截图核对）
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
OUT = ROOT / "preflight.html"
VENDOR = ROOT / "scripts" / "vendor"

PROXY = os.environ.get("PREFLIGHT_PROXY", "http://127.0.0.1:2080")


def github_render() -> str:
    body = json.dumps({"text": README.read_text(encoding="utf-8"), "mode": "gfm"})
    result = subprocess.run(
        [
            "gh", "api", "--method", "POST", "/markdown",
            "--input", "-",
            "-H", "Accept: application/vnd.github+json",
        ],
        input=body,
        text=True,
        capture_output=True,
        env={**os.environ, "HTTPS_PROXY": PROXY, "HTTP_PROXY": PROXY},
    )
    if result.returncode != 0:
        sys.exit(f"调用 /markdown 失败：{result.stderr.strip()}")
    return result.stdout


def localize(html: str) -> str:
    def repl(match: re.Match[str]) -> str:
        path = match.group(2)
        if path.startswith(("http://", "https://", "data:")):
            return match.group(0)
        file = (ROOT / path).resolve()
        return f'{match.group(1)}="file://{file}"'

    return re.sub(r'(src|srcset)="([^"]+)"', repl, html)


def main() -> None:
    html = localize(github_render())
    light = (VENDOR / "github-markdown.css").read_text(encoding="utf-8")
    dark = (VENDOR / "github-markdown-dark.css").read_text(encoding="utf-8")

    page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>GitHub 渲染预演</title>
<style>{light}</style>
<style>@media (prefers-color-scheme: dark){{{dark}}}</style>
<style>
  html,body{{margin:0;padding:0;background:#fff}}
  @media (prefers-color-scheme: dark){{body{{background:#0d1117}}}}
  .banner{{max-width:1012px;margin:0 auto;padding:9px 16px;font-size:12.5px;text-align:center;
          color:#59636e;border-bottom:1px solid #d1d9e0;background:#f6f8fa}}
  .frame{{max-width:1012px;margin:0 auto;padding:32px 16px 80px}}
</style></head>
<body>
<div class="banner">预演 · 由 GitHub /markdown 接口渲染，与线上完全一致</div>
<div class="frame"><article class="markdown-body">{html}</article></div>
</body></html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"已生成 {OUT.name}（{OUT.stat().st_size // 1024} KB）")


if __name__ == "__main__":
    main()
