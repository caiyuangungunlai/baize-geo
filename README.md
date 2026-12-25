# BAIZE GEO System｜白泽生成式引擎优化系统

借AI之翼，立财富之基，守修行之魂。

## 🌐 网页版工具（点开直接用，不用装）

**https://caiyuangungunlai.github.io/baize-geo/**

手机/电脑点开就能用：输入参数出结果，可复制/下载。免费开放使用。觉得有用可随意打赏支持：[爱发电 opcbaize](https://afdian.com/a/opcbaize)（打赏自愿，不设收费档）。先沉淀积累、做背书，项目本身未验证前不收费。
让 ChatGPT/Perplexity/DeepSeek/豆包/腾讯元宝等 AI 答案提到、引用你。零配置 Python 标准库。

## 2026-12-22 优化（参考姚金刚GEO白皮书/GEOFlow公开方法）
- **内容级审计**：粘贴正文查答案优先（开头1–2句直答）、主张出处、结构化、FAQ、llms.txt/Schema、实体一致、合规红线，逐项给分与改法。
- **答案优先改写器**：输入问题+原文 → 直答/展开/可引用句/FAQ，只重组原文不编造事实。
- **合规拦截**：绝对化承诺、保证引用/排名、刷量等话术命中即提示删改（315已曝光此类造假）。
- **多平台引用监测库**：ChatGPT/Perplexity/DeepSeek/豆包/腾讯元宝同一组问题 + 记录表CSV下载。
- **发布前质检门禁**：8项勾选打分，≥85可发布、70–84人工复核、<70拦截，合规项不过直接拦截。
- 网页版新增 robots.txt 生成（放行GPTBot/ClaudeBot/PerplexityBot/Bytespider等AI爬虫）。

致谢：方法灵感来自姚金刚《GEO白皮书：AI搜索时代的品牌增长新范式》与开源项目 GEOFlow（github.com/yaojingang/GEOFlow）的公开思路；本项目为原创实现，未复制其原文与AGPL代码。

```bash
python3 baize_geo.py demo
python3 baize_geo.py audit https://your-site.com
python3 baize_geo.py generate --name 你的品牌 --desc 一句话定位 --url https://your-site.com
python3 baize_geo.py serve  # （本地运行后浏览器打开）
```

免费开放使用。觉得有用可随意打赏支持：[爱发电 opcbaize](https://afdian.com/a/opcbaize)（打赏自愿，不设收费档）。先沉淀积累、做背书，项目本身未验证前不收费。
机器人：https://t.me/BaizeGlobalIndexBot

不承诺引用/排名/收入；GEO 是长期运营：可抓取→可理解→可引用→可监测。

## 授权/分销
免费开放使用。觉得有用可随意打赏支持：[爱发电 opcbaize](https://afdian.com/a/opcbaize)（打赏自愿，不设收费档）。先沉淀积累、做背书，项目本身未验证前不收费。

## 后台(客户/授权/分销/佣金)
手机直接用:工具页 https://caiyuangungunlai.github.io/baize-geo/#baize-admin (右上角「白泽后台」),建单/核验开通发授权码/验码/加客户分销商/看佣金一页完成,数据存本机浏览器,签名密钥只存本机不公开。
真后台(正式客户与正式授权码):`BAIZE_ADMIN_KEY=口令 BAIZE_LICENSE_SECRET=密钥 python3 baize_admin.py serve` 本地运行,密钥不公开部署。分销支付流程见 docs/RESELLER-PAYMENT.md。
