#!/usr/bin/env python3
"""把方形头像裁成圆形 SVG。

GitHub 的 README 会剥掉 style 属性，没法用 border-radius，
只能把图片塞进 SVG 的 clipPath 里做圆形裁切。
图片以 data URI 内嵌，避免 SVG 引用外部资源被浏览器拦掉。

用法：python3 scripts/make-round-avatar.py [源图] [输出] [尺寸]
"""

from __future__ import annotations

import base64
import mimetypes
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "avatar.jpg"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets" / "avatar-round.svg"
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 96

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 {s} {s}" role="img" aria-label="avatar">
  <defs>
    <clipPath id="round"><circle cx="{h}" cy="{h}" r="{h}" /></clipPath>
  </defs>
  <image href="data:{mime};base64,{data}" x="0" y="0" width="{s}" height="{s}"
         preserveAspectRatio="xMidYMid slice" clip-path="url(#round)" />
</svg>
"""


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"源图不存在: {SRC}")

    mime = mimetypes.guess_type(SRC.name)[0] or "image/jpeg"
    data = base64.b64encode(SRC.read_bytes()).decode()
    half = SIZE / 2

    OUT.write_text(
        TEMPLATE.format(s=SIZE, h=f"{half:g}", mime=mime, data=data),
        encoding="utf-8",
    )
    print(f"已生成 {OUT.relative_to(ROOT)}  ({OUT.stat().st_size // 1024} KB, {SIZE}px 圆形)")


if __name__ == "__main__":
    main()
