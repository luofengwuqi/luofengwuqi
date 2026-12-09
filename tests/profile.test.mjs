import assert from "node:assert/strict";
import fs from "node:fs";
import { test } from "node:test";

const read = (path) => fs.readFileSync(new URL(`../${path}`, import.meta.url), "utf8");
const exists = (path) => fs.existsSync(new URL(`../${path}`, import.meta.url));

const REMOTE_OK = /^https:\/\/raw\.githubusercontent\.com\//;

test("README 中每个 img 都有 alt，本地图片必须真实存在", () => {
	const markdown = read("README.md");

	for (const found of markdown.matchAll(/<img\s+[^>]+>/g)) {
		const tag = found[0];
		assert.match(tag, /alt="[^"]+"/, `缺少 alt: ${tag}`);

		const src = tag.match(/src="([^"]+)"/)?.[1];
		assert.ok(src, `缺少 src: ${tag}`);
		if (REMOTE_OK.test(src)) continue;

		assert.equal(exists(src), true, `本地图片不存在: ${src}`);
	}

	assert.match(markdown, /assets\/avatar(-round)?\.(svg|jpg)/, "头像应使用本地文件");
	assert.equal(exists("assets/avatar-round.svg"), true, "圆形头像 SVG 不存在，先跑 scripts/make-round-avatar.py");
});

test("README 用 picture 提供深浅双主题，且指向 output 分支", () => {
	const markdown = read("README.md");

	assert.match(markdown, /<picture>/);
	assert.match(markdown, /\(prefers-color-scheme: dark\)/);
	assert.match(markdown, /\(prefers-color-scheme: light\)/);
	assert.match(markdown, /\/output\/snake-dark\.svg/);
	assert.match(markdown, /\/output\/snake\.svg/);
});

test("README 不引入第三方统计徽章或外链图片", () => {
	const markdown = read("README.md");
	assert.doesNotMatch(markdown, /shields\.io|komarev|github-profile-trophy|badgen\.net|vercel\.app/);
});

test("workflow 具备定时、手动触发与写权限", () => {
	const source = read(".github/workflows/snake.yml");

	assert.match(source, /schedule:/);
	assert.match(source, /workflow_dispatch:/);
	assert.match(source, /contents: write/);
	assert.match(source, /Platane\/snk/);
	assert.match(source, /snake\.svg/);
	assert.match(source, /snake-dark\.svg/);
	assert.match(source, /branch: output/);
	assert.match(source, /clean: true/);
});

test("workflow 不在 fork 里跑，也不引用任何密钥", () => {
	const source = read(".github/workflows/snake.yml");

	assert.match(source, /if: github\.repository == 'luofengwuqi\/luofengwuqi'/);
	assert.doesNotMatch(source, /secrets\.[A-Z_]+/);
	assert.doesNotMatch(source, /GH_PAT|PERSONAL_TOKEN|GITHUB_TOKEN\s*:/);
});

test("workflow 里每个 remote action 都写明版本", () => {
	const source = read(".github/workflows/snake.yml");
	for (const found of source.matchAll(/uses:\s*(\S+)/g)) {
		const ref = found[1];
		assert.match(ref, /@[\w.\-]+/, `action 未固定版本: ${ref}`);
	}
});
