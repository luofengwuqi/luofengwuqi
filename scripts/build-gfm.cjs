// 用真正的 GFM 渲染器（marked）+ GitHub 官方 markdown 样式生成预览
const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.resolve(__dirname, "..");
const markedMod = require(path.join(__dirname, "vendor", "marked.min.js"));
const render = (md) =>
  (markedMod.parse || markedMod.marked.parse)(md, { gfm: true, breaks: false });

const MIME = {
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".gif": "image/gif",
  ".webp": "image/webp",
};

function inlineAssets(html) {
  return html.replace(/(src|srcset)="(assets\/[^"]+)"/g, (all, attr, rel) => {
    const file = path.join(ROOT, rel);
    if (!fs.existsSync(file)) return all;
    const mime = MIME[path.extname(file).toLowerCase()] || "application/octet-stream";
    const b64 = fs.readFileSync(file).toString("base64");
    return `${attr}="data:${mime};base64,${b64}"`;
  });
}

const PLACEHOLDER = `<div class="snake-placeholder">
  <strong>贡献格子动画</strong>
  <span>首帧 push 后在 Actions 跑完 workflow 才会生成。README 已指向 output 分支的 snake.svg / snake-dark.svg。</span>
</div>`;

const markdown = fs.readFileSync(path.join(ROOT, "README.md"), "utf8");
let body = render(markdown);
body = body.replace(/<picture>[\s\S]*?<\/picture>/g, PLACEHOLDER);
body = inlineAssets(body);

const light = fs.readFileSync(path.join(__dirname, "vendor", "github-markdown.css"), "utf8");
const dark = fs.readFileSync(path.join(__dirname, "vendor", "github-markdown-dark.css"), "utf8");

const page = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>README 预览 · luofengwuqi</title>
<style>${light}</style>
<style>@media (prefers-color-scheme: dark){${dark}}</style>
<style>
  html, body { margin: 0; padding: 0; }
  body { background: #ffffff; }
  @media (prefers-color-scheme: dark) { body { background: #0d1117; } }

  /* GitHub 会保留 align 属性并据此居中，这里补上同等规则 */
  p[align="center"], h3[align="center"], div[align="center"] { text-align: center; }
  .markdown-body p[align="center"] img { display: inline-block; }
  .markdown-body sub { vertical-align: baseline; font-size: 65%; opacity: .75; }

  .frame { max-width: 1012px; margin: 0 auto; padding: 40px 16px 96px; }
  .banner {
    max-width: 1012px; margin: 0 auto; padding: 9px 16px;
    font-size: 12.5px; text-align: center; color: #59636e;
    border-bottom: 1px solid #d1d9e0; background: #f6f8fa;
  }
  @media (prefers-color-scheme: dark) {
    .banner { color: #9198a1; border-color: #3d444d; background: #151b23; }
  }

  .snake-placeholder {
    border: 1px dashed #d1d9e0; border-radius: 6px; padding: 28px 20px;
    text-align: center; font-size: 13.5px; line-height: 1.8;
    color: #59636e; background: #f6f8fa;
    display: flex; flex-direction: column; gap: 6px;
  }
  .snake-placeholder strong { font-weight: 600; color: #1f2328; }
  @media (prefers-color-scheme: dark) {
    .snake-placeholder { border-color: #3d444d; color: #9198a1; background: #151b23; }
    .snake-placeholder strong { color: #e6edf3; }
  }
</style>
</head>
<body>
<div class="banner">本地预览 · GFM 渲染器 marked v15 + GitHub 官方 markdown 样式</div>
<div class="frame">
  <article class="markdown-body">
${body}
  </article>
</div>
</body>
</html>
`;

const out = path.join(ROOT, "preview-gfm.html");
fs.writeFileSync(out, page, "utf8");
console.log(`已生成 preview-gfm.html (${Math.round(fs.statSync(out).size / 1024)} KB)`);
