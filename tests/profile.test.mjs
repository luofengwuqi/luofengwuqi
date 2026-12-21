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

	assert.match(markdown, /<img[^>]+src="assets\/desk-banner\.png"[^>]+width="100%"/, "顶部应使用本地通栏背景图");
	assert.equal(exists("assets/desk-banner.png"), true, "背景图不存在");
});

test("README 展示中文自介与链接，旧头像已清理", () => {
	const markdown = read("README.md");
	const plainIntro = markdown.replaceAll("**", "");
	const intro = [
		"# 我是芜柒 幸会",
		"这是一只码龄三年的java苦手 同时也在积极拥抱AI时代",
		"爱折腾 手搓过软件 捡垃圾搭了服务器",
		"也是个捯饬各种乐器 抱着ACG不撒手的私宅（）",
		"了解更多：[www.hundun.fashion](https://www.hundun.fashion/)",
		"合作联系：[luofengwuqi@gmail.com](mailto:luofengwuqi@gmail.com)",
	];

	for (const line of intro) {
		assert.ok(plainIntro.includes(line), `缺少简介：${line}`);
	}
	assert.doesNotMatch(markdown, /avatar-round|assets\/avatar|音乐区最失败的程序媛|Repositories/);

	for (const legacy of [
		"assets/avatar.jpg",
		"assets/avatar-round.svg",
		"scripts/make-round-avatar.py",
	]) {
		assert.equal(exists(legacy), false, `旧资源未清理：${legacy}`);
	}
});

test("README 保留右侧的八项技术栈图标", () => {
	const markdown = read("README.md");
	const stack = markdown.match(/<img\b[^>]*\bsrc="assets\/stack\.svg"[^>]*>/)?.[0];
	assert.ok(stack, "缺少技术栈图片");
	assert.match(stack, /\balign="right"/);
	assert.match(stack, /alt="技术栈：Java、Spring Boot、MySQL、Redis、Vue 3、Electron、Linux、Git"/);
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
