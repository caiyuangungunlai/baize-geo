# GEO原理与方法（姚金刚GEOFlow思路原创实现）

原理：AI先理解问题→检索召回→交叉校验→生成答案。GEO让真实、结构清晰、可信信息被找到、理解、引用。争引用/提及，不是搜索排名。

三要素：数据（品牌事实母库）、内容（答案块）、投放（AI会看会信的位置）。
流水线：问题集→基线诊断→事实母库→AI生产→质检门禁(85通过/70人工/以下拦截)→人工审核→分发(自有站/GitHub/公众号/X/知乎等)→AI可见度监测→回知识库。

平台覆盖：ChatGPT Search、Perplexity、Claude、Gemini/AI Overviews、豆包、Kimi、秘塔、DeepSeek、文心、天工。爬虫放行GPTBot/OAI-SearchBot/PerplexityBot/ClaudeBot/Google-Extended/Bytespider/CCBot等。

自己直接可用：demo生成文件部署到网站根目录，audit查分，serve网页审计。无网站先用GitHub主页+文章做事实母库。

参考：姚金刚GEOFlow公开方法、Princeton GEO研究，原创实现不复制代码。


## 2026-12-22 落地
审计十维（答案优先/不绕弯/主张出处/外链/结构化/FAQ/llms+Schema/实体一致/关键词/合规红线）、答案优先改写器、多平台监测库（ChatGPT/Perplexity/DeepSeek/豆包/元宝）、质检门禁8项（合规必过）。网页版与Python版同逻辑。
