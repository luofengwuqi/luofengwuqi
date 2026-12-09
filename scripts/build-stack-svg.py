#!/usr/bin/env python3
"""把一排技术图标合成为一张 SVG，供 README 右栏浮动使用。

GitHub 的 README 里没法让一组 <img> 整体浮动（只有单个 img 能 float），
所以右栏必须是一张图。直接内嵌各图标的路由（不用 base64）体积更小，
且这些图标都没有 <style> 块，不会互相污染样式。

用法：python3 scripts/build-stack-svg.py
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"
OUT = ROOT / "assets" / "stack.svg"

ORDER = ["java", "spring", "mysql", "redis", "vuejs", "electron", "linux", "git"]
COLUMNS = 4
ICON = 48
GAP = 16
TITLE = "Languages & Tools"
TITLE_SIZE = 18
TITLE_COLOR = "#6e7781"
TITLE_BASELINE = 22
ROW_TOPS = [44, 44 + ICON + 12]

WIDTH = COLUMNS * ICON + (COLUMNS - 1) * GAP
HEIGHT = ROW_TOPS[-1] + ICON


def load_icon(name: str) -> tuple[str, float]:
    path = ICONS / f"{name}.svg"
    raw = path.read_text(encoding="utf-8").strip()

    view = re.search(r'viewBox="([^"]+)"', raw)
    if view:
        parts = [float(v) for v in re.split(r"[ ,]+", view.group(1).strip())]
        size = max(parts[2], parts[3])
    else:
        size = 128.0

    inner = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S)
    if not inner:
        raise SystemExit(f"无法解析 {path.name}")

    return inner.group(1).strip(), size


def main() -> None:
    groups = []
    for index, name in enumerate(ORDER):
        inner, size = load_icon(name)
        col = index % COLUMNS
        row = index // COLUMNS
        x = col * (ICON + GAP)
        y = ROW_TOPS[row]
        scale = ICON / size
        groups.append(
            f'  <g transform="translate({x},{y}) scale({scale:.5f})">\n    {inner}\n  </g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}"
     viewBox="0 0 {WIDTH} {HEIGHT}" role="img">
  <title>{TITLE.replace("&", "&amp;")}</title>
  <text x="0" y="{TITLE_BASELINE}" font-family="system-ui, -apple-system, 'Segoe UI', 'PingFang SC', sans-serif"
        font-size="{TITLE_SIZE}" font-weight="600" fill="{TITLE_COLOR}">{TITLE.replace("&", "&amp;")}</text>
{chr(10).join(groups)}
</svg>
"""

    OUT.write_text(svg, encoding="utf-8")
    print(f"已生成 {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB, {WIDTH}×{HEIGHT})")


if __name__ == "__main__":
    main()
