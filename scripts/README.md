# 维护说明

这个仓库的 `README.md` 会渲染在 GitHub 个人主页顶部，**前提是仓库名与账号名完全相同**（`luofengwuqi/luofengwuqi`），且仓库为 public。

## 目录

| 路径 | 作用 |
|---|---|
| `README.md` | 主页内容。只用 GitHub 允许的标签（`align` / `width` / `height` / `<picture>`），`style` 属性会被 GitHub 剥掉 |
| `assets/avatar.jpg` | 头像，112×112 显示 |
| `assets/icons/*.svg` | 技术图标，来源 Devicon，显示尺寸 42×42 |
| `.github/workflows/snake.yml` | 每日生成贡献格子动画 |
| `tests/profile.test.mjs` | README 契约测试，Action 里生成前先跑 |
| `scripts/build-preview.py` | 本地预览，把 README 渲染成自包含 HTML |

## 本地检查

```bash
node --test tests/*.test.mjs
python3 scripts/build-preview.py   # 生成 preview.html，浏览器打开
```

测试锁住的几条规矩：

- 每个 `<img>` 必须有 `alt`，本地路径必须真实存在（防止主页出现破图）
- 禁止 `shields.io` / `komarev` / `github-profile-trophy` 这类第三方卡片（服务挂了主页就废）
- workflow 不许出现 `secrets.*`，也不许把 PAT 写进去

## 动画是怎么来的

`snake.yml` 每天 01:00 UTC（北京 9:00）、push 到 main、以及手动触发时运行：

1. `node --test` 先校验 README
2. `Platane/snk/svg-only` 用提交记录生成两张 SVG（浅色 / 深色，配色通过 URL 参数传，`#` 要写成 `%23`）
3. `JamesIves/github-pages-deploy-action` 把 `dist/` 推到 **`output` 分支**（`clean: true`）

产物不推 main 的原因：每天一次 bot 提交会把提交历史弄脏，还会触发其他 CI。`output` 分支只放生成物，main 保持干净。

README 里用 `raw.githubusercontent.com/<user>/<user>/output/snake.svg` 引用，所以内容更新后 README 一个字都不用改。

## 首次上线

1. 建同名 public 仓库，勾上 Add a README
2. 把本目录内容推上去
3. Settings → Actions → General → Workflow permissions → **Read and write**
4. Actions → Update contribution animation → Run workflow
5. 等 `output` 分支出现，主页刷新

## 注意事项

- 公开仓库的定时 workflow 若连续 60 天无活动，GitHub 会自动停用，需在 Actions 页重新启用
- `snake.yml` 里 action 目前用 `@v3` / `@v4` 标签，对外部依赖敏感的话建议改成 commit SHA
- 想把某个开源项目挂到主页，在 `README.md` 里加一段 `<h3>Projects</h3>` + 链接即可，测试不会拦
