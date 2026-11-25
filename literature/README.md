# 文献索引与全文

[catalog.csv](catalog.csv) 含 142 条归并后的题录。当前 HSSC 写作库的 22 条记录在 `current_HSSC` 列标为 1。其余来自项目历史稿、武侠游戏本地化专题、大模型测评专题及项目对应的 Zotero 收藏。每条题录的来源保存在 `collections` 列，原引用键可在 [source_keys.csv](source_keys.csv) 查询。历史候选入库不代表已在当前论文中引用。

书目按 DOI 与规范化标题归并。同题而 DOI 不同的版本分别保留，可通过 `related_title_versions` 追溯，例如预印本和会议出版版。合并后的 [references.bib](references.bib) 可导入 Zotero。单独复编本轮论文时可使用 [current_hssc.bib](current_hssc.bib)。

本批存入 **23 份 PDF**，其中 11 份是按题名或 DOI 匹配的本地 Zotero 附件，12 份来自所收题录的官方开放获取页面。补取文件经 PDF 格式及首页标题匹配检查。[fulltext_manifest.csv](fulltext_manifest.csv) 记录每份 PDF 的类型、来源页、公开下载地址（如有）及页数。当前 HSSC 书目中有 12 条附本版本全文；软件、游戏官网、专著和部分文章保留各自的登记链接。
