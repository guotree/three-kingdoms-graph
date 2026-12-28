# 三国演义人物关系图谱

**[在线探索](https://guotree.github.io/three-kingdoms-graph/) · [下载单文件 HTML](https://github.com/guotree/three-kingdoms-graph/releases/latest/download/three-kingdoms-graph.html) · [完整离线包](https://github.com/guotree/three-kingdoms-graph/releases/latest/download/three-kingdoms-graph.zip) · [反馈勘误](https://github.com/guotree/three-kingdoms-graph/issues/new/choose)**

从桃园结义到三分归晋，按回目追踪人物之间的亲缘、交游、仕奉与交锋。图谱依据《三国演义》一百二十回的小说叙述整理。

**1,160 位人物　·　4,195 条关系　·　39 类关系　·　19 支家族谱系**

[![赤壁之战中周瑜的关系图和人物详情](assets/preview.webp)](https://guotree.github.io/three-kingdoms-graph/#p=周瑜&e=43-50)

## 从周瑜和鲁肃读起

1. 打开[赤壁之战，第 43–50 回](https://guotree.github.io/three-kingdoms-graph/#p=周瑜&e=43-50)，在「查两人关系」中选中周瑜和鲁肃。
2. 展开「查看出处位置」。第 44 回，孙权任命周瑜为大都督、鲁肃为赞军校尉，两人的这条关系记作「同僚」。
3. 切回[全书中的周瑜](https://guotree.github.io/three-kingdoms-graph/#p=周瑜)，在详情里查「鲁肃」，还能看到第 29 回的「举荐」和「友人」。搜索表字「公瑾」也能找到周瑜。

还可以直接翻阅[家族谱系](https://guotree.github.io/three-kingdoms-graph/#t=tree)，点击人名回到图谱。复制浏览器地址即可分享当前人物和回目范围。

## 在手机上浏览

- 点选人物后，长按周围的人名可预览两人的关系和回目。松手后仍选中原来的人物。
- 竖屏时，在底部卡片的人名上向上滑动可展开详情，向下滑动可收起。横屏时，详情显示在右侧。
- 点「筛选」调整回目、势力或关系类型，选好后点「完成」。在「家族谱系」中，点「家族目录」可直接跳到某一家族。

## 数据与出处

[关系数据](data/relations.json) 用人物 ID 区分同名人物。`aid`、`bid` 对应 `persons` 的键，`id` 标识一条关系。[家族谱系](data/trees.json) 记录支系和亲属结构。

人物索引中有 6 人暂未收录可确认的关系（`deg` 为 0）。搜索姓名仍可查看简介和出场回目。

主证和 `corroboration` 中的补证保留回目 `ch`、版本 `evidence` 和正文位置 `span`。JSON 从 0 开始，右端不计入。网页从 1 开始，两端均计入。定位时去掉回目标题和空白，保留标点。公开数据省略原文引句。详见[来源说明](SOURCES.md)。

## 本地构建

直接阅读可下载单文件 HTML，用浏览器离线打开。完整 ZIP 含图谱、逐回表、数据和构建源码。

修改 [网页模板](src/template.html) 或 [渲染逻辑](scripts/render.py) 后，在仓库根目录运行以下命令。使用 Python 3.12，仅依赖标准库。

```bash
python -B scripts/build.py
```

| 输出 | 内容 |
| --- | --- |
| `dist/site/index.html` | 可离线使用的单页图谱 |
| `dist/relations.md` | 人物索引、谱系和逐回关系表 |
| `dist/three-kingdoms-graph.zip` | 完整离线包 |

欢迎提交纠错建议或改进代码。反馈数据问题时请附上相关人物、回目和判断理由，有关系 ID 时也请一并附上。

## 许可

Copyright © 2026 guotree。项目原创代码、数据整理和文档采用 [GNU GPL 3.0](LICENSE)（`GPL-3.0-only`）。许可范围不包含第三方电子底本。
