# BAIZE GEO Business OS — 阶段1 项目审计与技术架构

日期：2026-12-23｜品牌：opc|白泽｜借AI之翼，立财富之基，守修行之魂
产品模式：Agency 服务公司｜市场：中国 + 全球｜自己接客户、自己交付、发展代理商

## 现有资产审计
- GEO 工作台（docs/index.html）：六维审计、答案改写、引用监测、质检门禁、部署包、定价分销、白泽后台（建单/授权码/验码/佣金），已上线 GitHub Pages。
- Python 版 baize_geo.py / baize_admin.py / baize_license.py + 测试。
- 收款：爱发电 ¥99 工作流包 / ¥499 诊断。TG INDEX 机器人。
- 缺口：无多租户账号体系、无 CRM/财务/代理全流程、无客户/代理门户、无服务端数据隔离。

## 目标架构（按方案全量）
- 前端：Next.js（中英文 i18n）→ 先行交付静态版 Agency Console（docs/os/，12 模块+双门户+7 角色，localStorage 数据层，接口形状与 Supabase 表一致，切换只换数据层）。
- 后端：Supabase PostgreSQL，多租户（org_id）+ RLS 按 SELECT/INSERT/UPDATE/DELETE 分别建策略，服务端再校验，双重隔离。
- 内容工程：GEOFlow（AGPL，只借鉴方法/走集成规范，不复制代码；闭源白标需商业授权）。
- 部署：Vercel（前端）+ Supabase（DB/Auth/Storage）。

## 12 模块 + 双门户
01 经营总览 02 CRM 03 客户 04 竞品情报 05 GEO 诊断 06 Prompt 监测 07 内容生产
08 渠道分发 09 报告 10 财务 11 代理 12 设置；/portal 客户门户；/partner 代理门户。

## 7 角色
Owner 全部 / Admin 日常运营 / Strategist 研究诊断 / Operator 内容交付 /
Finance 收款佣金 / Client 只看授权项目 / Partner 只看自己推荐。

## 9 阶段执行与状态
1. 项目审计+架构 ✅ 本文件
2. Next.js+登录+多语言 → 静态版已交付（角色切换模拟登录态；i18n 结构预留），Next.js 工程待 Vercel 账号
3. Supabase 数据库+RLS → schema.sql 已交付，待 Supabase 账号执行
4. CRM+客户管理 ✅ 静态版真功能（增删改查/搜索/管道金额联动）
5. GEO 调研监测 ✅ 诊断中心+Prompt 监测（五引擎采样记录/提及率联动）
6. GEOFlow 接入 → 集成规范见下，待部署环境
7. 客户门户+报告 ✅ /portal + 报告中心
8. 财务+代理 ✅ 财务中心+代理中心+/partner（收款自动算佣金）
9. 自动化+安全测试 → 上线候选版前执行（RLS 跨租户测试清单见 schema.sql 注释）

## GEOFlow 集成规范（摘要）
白泽管商业闭环（客户/合同/收款/报告），GEOFlow 管内容工程（知识库/AI生产/质检/审核/多站发布）。
对接点：客户与项目 ID 映射、内容 Brief 下发、审核状态回传、发布链接回写渠道分发中心、可见性数据回写 Prompt 监测。
