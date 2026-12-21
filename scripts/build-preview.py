#!/usr/bin/env python3
"""把 README.md 渲染成本地预览页（无依赖、离线可用）。

用法：python3 scripts/build-preview.py
输出：preview.html（图片内联为 data URI，自包含单文件）
"""

from __future__ import annotations

import base64
import html
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
OUT = ROOT / "preview.html"


def inline_assets(markup: str) -> str:
    def repl(match: re.Match[str]) -> str:
        attr, path = match.group(1), match.group(2)
        if path.startswith(("http://", "https://", "data:")):
            return match.group(0)

        file = ROOT / path
        if not file.exists():
            return match.group(0)

        mime = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        b64 = base64.b64encode(file.read_bytes()).decode()
        return f'{attr}="data:{mime};base64,{b64}"'

    return re.sub(r'(src|srcset)="(assets/[^"]+)"', repl, markup)


def replace_remote_pictures(markup: str) -> str:
    """本地没有 output 分支，远端蛇形图必然 404，换成占位说明。"""

    def repl(_match: re.Match[str]) -> str:
        return (
            '<div class="placeholder">'
            '<b>贡献格子动画</b><br />'
            '首次 push 并在 Actions 里跑完 workflow 后生成；'
            'README 已指向 output 分支的 snake.svg / snake-dark.svg。'
            "</div>"
        )

    return re.sub(r"<picture>.*?</picture>", repl, markup, flags=re.S)


def block_to_html(block: str) -> str:
    block = block.strip()
    if not block:
        return ""

    heading = re.match(r"^(#{1,4})\s+(.*)$", block)
    if heading:
        level = len(heading.group(1))
        return f"<h{level}>{inline_text(heading.group(2))}</h{level}>"

    if block.startswith("<"):
        return block

    return f"<p>{inline_text(block)}</p>"


def inline_text(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(
        r"\[([^\]\n<>]+)\]\(((?:https?://|mailto:)[^\s)<>]+)\)",
        r'<a href="\2">\1</a>',
        text,
    )
    return text.replace("\\\n", "<br />\n")


def build_body(markdown: str) -> str:
    parts = re.split(r"\n\s*\n", markdown)
    return "\n".join(block_to_html(p) for p in parts if p.strip())


TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>README 本地预览 · luofengwuqi</title>
<style>
  :root {{
    --bg: #ffffff; --fg: #1f2328; --muted: #59636e;
    --line: #d1d9e0; --card: #f6f8fa;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #0d1117; --fg: #e6edf3; --muted: #9198a1;
      --line: #3d444d; --card: #151b23;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--fg);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
                 "Microsoft YaHei", Helvetica, Arial, sans-serif;
    font-size: 16px; line-height: 1.5;
  }}
  .banner {{
    padding: 10px 16px; background: var(--card);
    border-bottom: 1px solid var(--line);
    font-size: 12.5px; color: var(--muted); text-align: center;
  }}
  main {{ max-width: 880px; margin: 0 auto; padding: 40px 32px 96px; }}
  main p {{ margin: 0 0 16px; }}
  main p[align="center"] {{ text-align: center; }}
  h3 {{
    font-size: 1.25em; font-weight: 600; margin: 28px 0 12px;
    padding-bottom: 7px; border-bottom: 1px solid var(--line);
  }}
  h3:first-of-type {{ margin-top: 32px; }}
  a {{ color: #0969da; text-decoration: none; }}
  @media (prefers-color-scheme: dark) {{ a {{ color: #4493f8; }} }}
  a:hover {{ text-decoration: underline; }}
  img {{ max-width: 100%; vertical-align: middle; }}
  code {{
    background: var(--card); padding: .2em .4em; border-radius: 6px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 85%;
  }}
  .placeholder {{
    border: 1px dashed var(--line); border-radius: 8px;
    padding: 28px 20px; text-align: center; color: var(--muted);
    background: var(--card); font-size: 13.5px; line-height: 1.8;
  }}
  .placeholder b {{ color: var(--fg); font-weight: 500; }}
</style>
</head>
<body>
<div class="banner">本地预览 · 与 GitHub 渲染基本一致（GitHub 会再套一层自己的样式）</div>
<main>
{body}
</main>
</body>
</html>
"""


def main() -> None:
    markdown = README.read_text(encoding="utf-8")
    body = build_body(markdown)
    body = replace_remote_pictures(body)
    body = inline_assets(body)
    OUT.write_text(TEMPLATE.format(body=body), encoding="utf-8")
    print(f"已生成 {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
