# 好文章，精选（articles）

精选文章与译文的静态站点，托管在 GitHub Pages。

- 站点地址：https://wenxiaoyu.github.io/articles/
- 仓库：https://github.com/wenxiaoyu/articles

## 目录结构

```
index.html                              站点首页（文章列表）
demystifying-evals-for-ai-agents/
  index.html                            文章正文（自包含 HTML）
  assets/                               文中配图
migrating-api-to-rust/
  index.html                            文章正文（自包含 HTML）
  assets/                               文中配图
components-of-agent-memory/
  index.html                            文章正文（自包含 HTML）
  assets/                               文中配图
scripts/check_site.py                   构建前校验脚本
.github/workflows/deploy-pages.yml      Pages 自动部署流水线
```

## 新增文章

1. 在仓库根目录新建 `<slug>/index.html`，配图放到 `<slug>/assets/`，以相对路径引用（如 `assets/fig.png`）。
2. 在首页 `index.html` 的列表中加一条指向 `<slug>/` 的条目。
3. 本地校验：`python3 scripts/check_site.py`
4. 提交并推送到 `main`，流水线会自动校验、上传并部署到 Pages。

## 部署流水线

`.github/workflows/deploy-pages.yml`：

- 触发：推送到 `main`，或手动 `workflow_dispatch`
- Build：检出 → `scripts/check_site.py` 校验 HTML 结构与本地引用 → 打包 `_site/`（排除 `.github`、`scripts`、`README.md`）
- Deploy：通过官方 `actions/deploy-pages` 发布到 GitHub Pages 环境

首次部署需要在仓库 Settings → Pages 中把 Source 设为 **GitHub Actions**（已通过 API 配置）。
