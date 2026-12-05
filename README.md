# 科研与产品方向研讨资料站

跨领域前沿研究、国家科技奖励、论文精读与产业观察的可检索阅读站点。

网站包含 181 项国奖、23 项学术资料、15 份关键章节精读和 10 条产业入口。资料截止日期为 2026 年 12 月 4 日。国奖样本为定向收录，主题组属于分析分类；产业数据沿用相应发布主体的证据口径。

国奖检索、前沿研究、论文与精读、产业观察四个标签页均提供可搜索的连续列表，完整展示筛选结果。点击条目打开悬浮卡片，精读正文和关联资料在卡片内展开；关闭后保留搜索、筛选及列表位置。桌面端卡片居中，手机端从底部展开。

## 本地构建

要求 Python 3.10 或更高版本。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory public
```

访问 `http://127.0.0.1:8765/`。`public/` 为生成目录，可部署到静态网站托管服务；构建完成后，也可直接在浏览器中打开 `public/index.html`。网页无需从第三方加载字体、脚本或样式。

## 新增标签页

在 `content/documents/` 中新增 Markdown 文件，例如 `product-directions.md`，并以一级标题开头。在 `site.config.json` 的 `tabs` 数组中追加：

```json
{
  "id": "product-directions",
  "label": "产品方向",
  "kind": "article",
  "document": "product-directions"
}
```

重新构建即可。标签页顺序与配置数组一致，Markdown 的二级标题自动形成列表条目，正文在悬浮卡片内展示。站内资料链接使用 `#doc/文件名`，打开关联卡片；已有标签页使用 `#标签页id`。原始来源使用完整 HTTPS 链接。

前沿研究列表从研究综述的“九条主线”和“八个研究问题”表格生成。产业卡片依据产业报告中的官方来源链接匹配对应章节；新增产业条目时须同时补充报告中的案例解读与原始链接。

## 更新研究资料

`content/awards.csv` 保存当前国奖数据；`papers.json`、`industry.json` 保存题录与来源；`documents/` 保存阅读正文。精读编号由论文条目的 `note` 字段关联。

在完整研究工作区内，可同步研讨目录的现有成果并构建：

```sh
python3 scripts/build.py --sync
```

源资料不在站点上一级目录时，通过 `--source /absolute/path/to/research` 指定。同步范围限定为国奖清单、学术题录、精读与产业报告；新增的其他专题文件保持原样。同步后应核对内容和来源，再提交发布。

## GitHub Pages

站点通过 `.github/workflows/pages.yml` 构建和发布，推送到 `main` 后自动更新。仓库的 Pages 发布来源须选择 **GitHub Actions**。

这是公开网站，源码和发布内容均可公开访问。发布目录只包含所选研究成果及国奖 Excel、CSV；原始研究工作区的其他文件不参与构建。访问权限由托管平台决定，`robots.txt` 和网页 `noindex` 仅用于搜索索引控制。
