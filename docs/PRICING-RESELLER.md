# BAIZE GEO 授权/分销/定价（同行调研后落地）

借AI之翼，立财富之基，守修行之魂。

## 同行怎么做（2026-12公开价核查）
- 自助监测工具：Otterly €29/189/489、Peec $95/245/495（按prompt/模型计费）、AthenaHQ 免费300credits→$295/月、Profound 企业定制（停自助档）、Semrush AI $99/域名。卖的是监测看板，不做交付。
- Agency/白标：Peec Agency $245(3客户)/495(10)/795(25)，Rankscale €385起白标，GEO工具Agency定制含white-label+resale rights。按客户workspace/prompt池/credits三种计量。
- 代运营服务：海外agency $1,800–60,000/月、审计$1,500–12,000/次；姚金刚建议小服务商垂直切入、服务定价5–10万区间打造标杆（公开课纪要口径，非收入承诺）。GEOFlow开源AGPL，白标闭源需商业授权——开源引流、服务/授权赚钱。

## BAIZE差异化
1. 中文+国内AI平台（豆包/Kimi/秘塔/DeepSeek/文心/天工）+海外平台同测，同行多只测海外。
2. 不只监测：审计→生成llms/Schema/FAQ→质检门禁→人工审核→分发→监测闭环交付。
3. OPC低价切入：¥99起（同行$29–95起），卖诊断与代部署服务，工具开源可查不黑盒。
4. 与白泽生态联动：TG INDEX收录、Global Growth找买家、GIA情报，GEO负责被AI发现。

## 定价与授权开通
| 档 | 价格 | 品牌 | prompts | 白标 | 转售 |
|---|---|---|---|---|---|
| 免费 | ¥0 |1|10|-|-|
| Pro | ¥99/月 |1|50|-|-|
| Growth | ¥299/月 |3|150|✓|-|
| Agency | ¥999/月 |10|500|✓|✓|
| 分销合伙人 | ¥2999/月 |25|1500|✓|✓|

开通流程：爱发电 afdian.com/a/opcbaize 付款备注档位+品牌名 → 截图私信核验 → 管理员发授权码：
`BAIZE_LICENSE_SECRET=你的密钥 python3 baize_license.py issue --plan pro --customer 品牌名 --days 30`
客户验证：同密钥环境 `python3 baize_license.py verify 授权码`。密钥只放环境变量，不进GitHub/聊天。
诚实边界：离线授权码是软门槛，懂技术可绕；真正卖监测数据、交付服务与案例，不承诺引用/排名/收入。

## 分销
- 分销合伙人转售Agency/Pro，佣金实际到账30%起，续费同比例；`python3 baize_license.py commission --sales 10000` 测算。
- 白标报告可换分销商logo，须标Sponsored/服务方，不得伪造引用数据、不得承诺AI必推荐。
- 禁止：刷量、堆低质AI内容、冒充官方、社工/版权资源。
