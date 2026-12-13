# tarka.cn 实例事实册

> 采集时间：2026-12-13 · 采集方式：生产 SSH（`/home/guxiao/verorun`）+ 生产库直连 + 线上 HTTP 探测
> 本册只写已观测到的事实，不写应当如何。任何规约条款必须能指回本册条目，指不回的不写。
> 证据格式：`schema.table` 全名 + 行数 + 采集日；前列为可复现命令。
> 复核周期：90 天；但站点发生结构级变更（主题覆盖、页面增删、路径迁移）时**立即重采**。

---

## 1. 实例身份

| 项 | 值 | 证据 |
|---|---|---|
| 域名 | `tarka.cn`（另有 `platform.` / `agent.` / `api.` + 3 条 `*.localhost`，后者仍在 `site_domains` 且 `is_published=1`） | `public.site_domains` 7 行 |
| 发行版 | `VR_EDITION=tarka` | `/home/guxiao/verorun/.env` |
| 内核版本 | `0.71.0` | `verorun/VERSION` |
| 部署路径 | `/home/guxiao/verorun` | 文件系统 |
| 数据库 | `appdb`；schema `public` + `site_builder`（**同名表并存，查数必须带 schema**） | `information_schema` |
| 进程 | 8081 auth / 8083 main_site / 8084 admin / 8085 health，均 gunicorn | `ps` |
| 插件 | 注册 24，`active` 24，`last_error` 非空 2 | `public.plugin_registry` |

---

## 2. 真实页面

来源：`site_builder.sb_pages` 18 行（17 `published` / 1 `draft`），逐条对 `https://tarka.cn/<slug>` 取状态码。

### 2.1 公开业务页（9）

| 路径 | HTTP | 线上 `<title>` | 来源 |
|---|---|---|---|
| `/` | 200 | **缺失** | `sb_pages.slug=home`（该 slug 自身 301，根路径直接渲染） |
| `/products` | 200 | **缺失** | `sb_pages.id=3004`，nav=1，`/solutions` 301 到此 |
| `/pricing` | 200 | **缺失** | `sb_pages.id=3012`，nav=1 |
| `/download` | 200 | **缺失** | `sb_pages.id=3003`，nav=1 |
| `/articles` | 200 | **缺失** | `sb_pages.id=3006`，nav=1 |
| `/about` | 200 | **缺失** | `sb_pages.id=3007`，nav=1 |
| `/contact` | 200 | **缺失** | `sb_pages.id=3009`，nav=1 |
| `/privacy_policy` | 200 | **缺失** | `sb_pages.id=3005`，nav=0 |
| `/terms_of_service` | 200 | **缺失** | `sb_pages.id=3010`，nav=0 |

> **全站 `<title>` 与 `meta description` 均为 0 个**（5 个页面实测 `grep -c "<title"` = 0、`name="description"` = 0）。`/pricing` 另缺 `<h1>`。这是 2026-12-03 主题整站覆盖后的直接结果，不是历史遗留。

### 2.2 演示页（7，均 HTTP 200 且未隔离）

| 路径 | HTTP | 在导航 | 来源 |
|---|---|---|---|
| `/classic` | 200 | 否 | `sb_pages.id=3127` |
| `/hosting_2` | 200 | 否 | `id=3128` |
| `/ebike` | 200 | 否 | `id=3129` |
| `/life_coach` | 200 | 否 | `id=3130` |
| `/campaign` | 200 | 否 | `id=3131` |
| `/business` | 200 | 否 | `id=3132` |
| `/avada-demo` | 200 | 否 | `id=3133`（Avada 演示页） |

`robots.txt` 为 `Allow: /`，以上 7 页无 `X-Robots-Tag`、无 `meta robots noindex`，可被搜索引擎收录。

### 2.3 不可达 / 重定向

| 路径 | 状态 | 说明 |
|---|---|---|
| `/solutions` | 301 → `/products` | 原订购页已并入产品页 |
| `/help` | **404** | 帮助中心已删除；`sitemap.xml` 仍收录；`/docs` 301 指向它 |
| `/news` | 301 → `/news/` | 自环，未落到 `/articles` |
| `/blog` | 301 → `/insights` | `insights` 不在 `sb_pages`，未验证可达 |
| `/avada_demo` | 404 | 该 slug 在 `sb_pages` 且 **nav=1**，即导航含死链 |
| `/ecommerce` | 404 | `sb_pages.id=3135` 仍为 `draft` |

`sitemap.xml` 共 9 条：收录 404 的 `/help`，漏掉 200 的 `/articles`。
首页导航 9 项：`/`、`/about`、`/articles`、`/contact`、`/download`、`/login`、`/pricing`、`/products`、`/register`。

---

## 3. 真实能力（插件 24，全部 active，2 个带错误）

| 插件 | 状态 | 备注 |
|---|---|---|
| Ad Management / AI Advisor / Analytics / Captcha / CogEvolution / Enterprise Verification / Health Check / Mini App Builder / OAuth Login / Omni Service / Project Workspace / Site Domains / Smart Coupons / SMS / Subscription / Vault / Wishlist / 通讯频道 / Email Service / Payment Gateway / Content Factory / AI Site Builder | active | 无错误 |
| **Search Hub** | active | `capability register_dag_nodes blocked: missing permission "dag"`（重复报） |
| **Survey & Forms** | active | `capability get_event_handlers blocked: missing permission "events"`（重复报） |

内容与站点能力真实在用：`cms_posts` 29、`cms_blocks` 225、`media_files` 14、`downloads` 5、`sb_pages` 18、`site_versions` 25、`site_builder_tasks` 15。

---

## 4. 真实数据量

### 4.1 `public` schema

| 表 | 行数 | 含义 |
|---|---|---|
| `public.users` | 4 | 注册用户 4 |
| `public.user_subscriptions` | 1 | 订阅记录 1 |
| `public.orders` / `public.billing_orders` | 0 / 0 | 零订单、零计费单 |
| `public.subscription_events` | 0 | 订阅事件零 |
| `public.contact_messages` | 0 | 客服表单零提交 |
| `public.user_tickets` | 7 | 工单 7（非表单来源） |
| `public.cms_posts` | 29 | 文章 29 |
| `public.cms_blocks` | 225 | 内容区块 225（2026-11-29 记 1100，减少 79%） |
| `public.cms_categories` | 11 | 栏目 11 |
| `public.media_files` | 14 | 媒体 14 |
| `public.downloads` | 5 | 下载资源 5 |
| `public.agent_tasks` | 144 | completed 83 / failed 60 / running 1 |
| `public.agent_conversations` | 12 | Agent 会话 12 |

### 4.2 `site_builder` schema（**此前误查 public 导致结论反向**）

| 表 | 行数 | 含义 |
|---|---|---|
| `site_builder.sb_pages` | 18 | 17 published / 1 draft |
| `site_builder.design_tokens` | 1 | site_key=`platform`，version **287**，4387 字节，`generated_by=wp_all_pages_override`，更新于 2026-12-03 16:36 |
| `site_builder.sb_themes` | 2 | `avada` v7.17.1（`status=active`，`reimport`，2026-11-28）；`avada-child`（`status=draft`，2026-11-30） |
| `site_builder.sb_theme_versions` | 36 | 主题版本 36 |
| `site_builder.site_versions` | 25 | 最新 `id=182`，2026-12-03 14:38 |
| `site_builder.site_builder_tasks` | 15 | completed 14 / brief 1 |
| `site_builder.site_builder_prompts` | 6 | 六个行业模板（corporate / ecommerce / education / iot_platform / local_service / personal） |

**主题事实**：Avada 导入时 `demo_manifest_imported:114`，即导入 114 个演示条目；`design_tokens` 由 `wp_all_pages_override` 整站覆盖为 Avada 的 `color1…color8`、`spacing`、`typography`。站点当前由 Avada 主题包渲染（页面头部可见 `/site-assets/pack/avada/*.css` 与 `--awb-*` 变量）。

---

## 5. 活 Agent（15，全 `is_active=1`）

判定口径：有 `completed` 任务 = 可用；有任务零成功 = 不可用；零任务 = 未运行。

| slug | 任务 | 成功 | 失败 | 最后活动 | 判定 |
|---|---|---|---|---|---|
| `athena` | 14 | 14 | 0 | 2026-12-13 | 可用（编排） |
| `service` | 16 | 16 | 0 | 2026-11-24 | 可用 |
| `ops` | 16 | 16 | 0 | 2026-11-24 | 可用 |
| `verifier` | 14 | 10 | 4 | 2026-11-24 | 可用 |
| `explorer` | 10 | 8 | 2 | 2026-11-24 | 可用 |
| `stock_analyst` | 10 | 10 | 0 | 2026-11-14 | 可用（已停 29 天） |
| `business` | 8 | 8 | 0 | 2026-11-24 | 可用 |
| `office` | 8 | 8 | 0 | 2026-11-24 | 可用 |
| `survey` | 6 | 6 | 0 | 2026-11-24 | 可用 |
| `builder` | 0 | 0 | 0 | 2026-11-24 | **未运行**（站点 18 页无一条任务归属它） |
| `content` | 0 | 0 | 0 | 2026-11-24 | **未运行** |
| `media` | 0 | 0 | 0 | 2026-11-24 | **未运行** |
| `finance` | 0 | 0 | 0 | 2026-11-24 | **未运行** |
| `translator` | 0 | 0 | 0 | — | **未运行** |
| `hr_recruiter` | 0 | 0 | 0 | — | **未运行** |

按 `target_agent_id` 可归属的任务 102 条，另有 42 条无归属（编排/系统任务）。`agent_prompts` 中 `rule/general` 唯一一行 19937 字符；`agent_prompt_bindings` 10 条，只覆盖 `athena` / `verifier` / `explorer`。

---

## 6. 能力边界（有能力定义、无业务结果）

规约不得写成"已具备的服务"：

- 零订单、零计费单、零订阅事件 → 支付链路无成交
- `contact_messages = 0` → 表单渠道无线索
- `email_sent = 0` → 邮件通道未启用
- `user_subscriptions = 1` 且 `orders = 0` → 订阅存在但无交易凭据
- `builder` / `content` / `media` / `finance` / `translator` / `hr_recruiter` 六角色零任务
- 全站无 `<title>` / `meta description` → SEO 元信息未生成

---

## 7. 已知缺陷（观测到，未修）

| # | 缺陷 | 证据 |
|---|---|---|
| D-1 | 全站 `<title>` 与 `meta description` 缺失（5 页实测为 0） | `curl -s \| grep -c "<title"` |
| D-2 | `/solutions` 301 → `/products`，规约仍以它作为订购入口 | `curl -sI` |
| D-3 | `/help` 404，但 `sitemap.xml` 收录、`/docs` 301 指向它、`03` 规约仍引用 | `curl -sI` |
| D-4 | `/news` 301 自环；`/blog` 301 → `/insights`（`insights` 不在 `sb_pages`） | `curl -sI` |
| D-5 | 导航含死链：`sb_pages.slug=avada_demo`（nav=1）实际 404，真实页是 `avada-demo` | `sb_pages.id=3134` |
| D-6 | 7 个演示页 200 对外可访问、无 noindex、`robots: Allow /` | 见 §2.2 |
| D-7 | `sitemap.xml` 收录 404 的 `/help`，漏 200 的 `/articles` | sitemap 9 条 |
| D-8 | 3 条 `*.localhost` 域名在 `site_domains` 且 `is_published=1` | `site_domains` id 19651–19653 |
| D-9 | `search_hub` 缺 `dag` 权限、`survey` 缺 `events` 权限 | `plugin_registry.last_error` |
| D-10 | 无 `strict-transport-security` 响应头（`12` SEC-02 要求 HSTS ≥ 31536000） | `curl -sI` |
| D-11 | `access-control-allow-origin: file://` 出现在响应头 | `curl -sI` |
| D-12 | `_manifest.yaml` 写 `edition: official`，生产为 `tarka` | `_manifest.yaml:3` |
| D-13 | 5 个角色零任务，`builder` 零任务而站点有 18 页 | `agent_matrix` |

---

## 8. 复现命令

```bash
# 页面可达性
for p in / /products /pricing /download /articles /about /contact \
         /privacy_policy /terms_of_service /solutions /help /news /avada_demo; do
  printf '%s %s\n' "$(curl -s -o /dev/null -w '%{http_code}' https://tarka.cn$p)" "$p"
done

# SEO 元信息是否缺失
curl -s https://tarka.cn/pricing | grep -c '<title'

# 库内计数（在 /home/guxiao/verorun 下，按 .env 的 PG_* 连接）
#   SELECT count(*) FROM site_builder.sb_pages;          -- 18
#   SELECT count(*) FROM site_builder.site_builder_tasks; -- 15
#   SELECT count(*) FROM public.site_builder_tasks;       -- 0（同名空表，勿误用）
#   SELECT count(*) FROM public.cms_blocks;               -- 225
```
