# tarka.cn 实例事实册

> 采集时间：2026-11-29 · 采集方式：生产库直连查询 + 线上 HTTP 探测
> 本册只写已观测到的事实，不写应当如何。任何规约条款必须能指回本册条目，指不回的不写。
> 复核方式见文末「复现命令」。

## 1. 实例身份

| 项 | 值 | 证据 |
| --- | --- | --- |
| 域名 | `tarka.cn` | HTTP 200 |
| 发行版 | `VR_EDITION=tarka` | `/home/guxiao/verorun/.env` |
| 部署路径 | `/home/guxiao/verorun` | 文件系统 |
| 数据库 | `appdb`，schema `public`，147 张表 | `information_schema.tables` |
| 插件 | 注册 24，`active` 24，带错误 2 | `plugin_registry` |

## 2. 真实页面（HTTP 200，共 10 个业务页 + 根）

| 路径 | 标题 | 状态 |
| --- | --- | --- |
| `/` | 含对外宣传语，按 D-8 待整改（本册不转录） | 200 |
| `/products` | 产品能力 - 塔卡投研 | 200 |
| `/solutions` | 授权与订购 - 塔卡投研 | 200 |
| `/download` | 下载中心 - 塔卡投研 | 200 |
| `/help` | 帮助中心 - 塔卡投研 | 200 |
| `/articles` | 文章 | 200 |
| `/about` | 关于我们 - 塔卡投研 | 200 |
| `/contact` | 联系我们 - 塔卡投研 | 200 |
| `/privacy_policy` | 隐私政策 - 塔卡投研 | 200 |
| `/terms_of_service` | 服务协议 - 塔卡投研 | 200 |

不存在或不可直接访问：

| 路径 | 状态 | 说明 |
| --- | --- | --- |
| `/pricing` | 404 | 订购页真实路径是 `/solutions`；但 `sitemap.xml` 收录了 `/pricing` |
| `/news/` | 301 | 跳转目标仍为 `/news/` 自身，未落到 `/articles` |

## 3. 真实能力（插件注册 24，可用 22）

| 插件 | 状态 | 备注 |
| --- | --- | --- |
| Ad Management | active | |
| AI Advisor | active | |
| AI Site Builder | active | `site_builder_tasks = 0`，从未执行过构建任务 |
| Analytics | active | |
| Captcha Service | active | |
| CogEvolution | active | |
| Content Factory | active | `cms_posts = 29`，真实在用 |
| Email Service | active | `email_sent = 0`，从未发出邮件 |
| Enterprise Verification | active | |
| Health Check | active | |
| Mini App Builder | active | |
| OAuth Login Config | active | |
| Omni Service | active | |
| Payment Gateway | active | `orders = 0`、`billing_orders = 0`，从未产生订单 |
| Project Workspace | active | |
| Search Hub | active | **异常**：`capability register_dag_nodes blocked: missing permission "dag"` |
| Site Domains | active | `site_domains = 7` |
| Smart Coupons | active | `coupon_codes = 0` |
| SMS Service | active | |
| Subscription | active | `user_subscriptions = 1` |
| Survey & Forms | active | **异常**：`capability get_event_handlers blocked: missing permission "events"` |
| Vault | active | |
| Wishlist | active | `favorites = 0` |
| 通讯频道 | active | |

## 4. 真实数据（业务表行数）

| 表 | 行数 | 含义 |
| --- | --- | --- |
| `users` | 4 | 注册用户 4 个 |
| `user_subscriptions` | 1 | 订阅记录 1 条 |
| `orders` | 0 | **零订单** |
| `billing_orders` | 0 | **零计费单** |
| `subscription_events` | 0 | 订阅事件零条 |
| `coupon_codes` | 0 | 优惠券零张 |
| `downloads` | 6 | 下载资源 6 个 |
| `download_events` | 58 | 下载发生 58 次 |
| `contact_messages` | 0 | **客服表单零提交** |
| `user_tickets` | 7 | 工单 7 张（非表单来源） |
| `cms_posts` | 29 | 文章 29 篇 |
| `cms_blocks` | 1100 | 内容区块 1100 个 |
| `cms_categories` | 11 | 栏目 11 个 |
| `media_files` | 14 | 媒体文件 14 个 |
| `favorites` | 0 | 收藏零条 |
| `email_sent` | 0 | **零邮件** |
| `agent_conversations` | 67 | Agent 会话 67 个 |
| `agent_tasks` | 133 | Agent 任务 133 个 |

## 5. 活 Agent（15 个 `is_active=1`，9 个有成功记录）

> §5 于 2026-12-01 重采：生产库 `agent_matrix` LEFT JOIN `agent_tasks` ON `target_agent_id`，按 slug 聚合。§1~§4、§6 仍为 2026-11-29 采集，未重采。

判定口径：**有 `completed` 任务 = 可用**；有任务但零成功 = 不可用；零任务 = 未运行。

| slug | 任务 | 成功 | 失败 | 运行中 | 最后活动 | 判定 |
| --- | --- | --- | --- | --- | --- | --- |
| `athena` | 48 | 42 | 6 | 0 | 2026-11-24 | 可用（编排） |
| `service` | 12 | 8 | 4 | 0 | 2026-11-24 | 可用 |
| `ops` | 8 | 7 | 1 | 0 | 2026-11-24 | 可用 |
| `verifier` | 8 | 5 | 3 | 0 | 2026-11-24 | 可用 |
| `explorer` | 7 | 3 | 3 | 1 | 2026-11-24 | 可用 |
| `stock_analyst` | 4 | 4 | 0 | 0 | 2026-11-14 | 可用（已停 15 天） |
| `business` | 3 | 3 | 0 | 0 | 2026-11-24 | 可用 |
| `office` | 3 | 3 | 0 | 0 | 2026-11-24 | 可用 |
| `survey` | 2 | 2 | 0 | 0 | 2026-11-24 | 可用 |
| `builder` | 19 | 0 | 19 | 0 | 2026-11-24 | **不可用（全败）** |
| `content` | 8 | 0 | 8 | 0 | 2026-11-24 | **不可用（全败）** |
| `media` | 6 | 0 | 6 | 0 | 2026-11-24 | **不可用（全败）** |
| `finance` | 5 | 0 | 5 | 0 | 2026-11-24 | **不可用（全败）** |
| `hr_recruiter` | 0 | 0 | 0 | 0 | — | **未运行**（2026-11-30 新建） |
| `translator` | 0 | 0 | 0 | 0 | — | **未运行** |

合计 133 任务：成功 77、失败 55、运行中 1。

## 6. 能力边界（已确认未发生）

以下不是"没有能力"，而是**有能力定义但从未产生业务结果**。规约不得把它们写成已具备的服务：

- 零订单、零计费单、零订阅事件、零优惠券核销 → 支付链路无成交
- 零客服表单提交（`contact_messages = 0`）→ 表单渠道未产生真实线索
- 零邮件发送（`email_sent = 0`）→ 邮件通道未启用
- 零站点构建任务（`site_builder_tasks = 0`、`site_blocks = 0`）→ 页面不是 Agent 搭的
- `translator` 零任务 → 翻译桥未上线

## 7. 已知缺陷（观测到，未修）

| # | 缺陷 | 证据 |
| --- | --- | --- |
| D-1 | `sitemap.xml` 收录 404 的 `/pricing`，漏掉 200 的 `/solutions` | sitemap 9 条 vs 实际 10 个业务页 |
| D-2 | `/news/` 301 指向自身 | `redirect_url = https://tarka.cn/news/` |
| D-3 | `/articles` 标题只有"文章"，与其余 9 页命名规则不一致 | `<title>文章</title>` |
| D-4 | Search Hub 缺 `dag` 权限，能力注册被阻断 | `plugin_registry.last_error` |
| D-5 | Survey & Forms 缺 `events` 权限 | 同上 |
| D-6 | builder / content / media / finance 四角色任务全败 | 19/8/6/5 全失败，零成功 |
| D-7 | `agent_matrix` 14 行全 `is_active=1`，含 1 个零任务、4 个零成功 | 见 §5 |
| D-8 | 首页 `<title>` 为对外宣传语，不描述产品事实，且已列入禁用话术（见 `GOVERNANCE.md` §6 M8） | `curl -s https://tarka.cn/ \| grep title` |

## 8. 复现命令

```bash
# 页面可达性与标题
for p in / /products /solutions /download /help /articles /about /contact /privacy_policy /terms_of_service /pricing /news/; do
  curl -s -o /dev/null -w "%{http_code} $p\n" https://tarka.cn$p
done

# 数据库：在 /home/guxiao/verorun 下
# 读 .env 的 PG_HOST/PG_PORT/PG_DB/PG_USER/PG_PASSWORD，执行
#   SELECT slug,is_active FROM agent_matrix;
#   SELECT name,status,last_error FROM plugin_registry;
#   SELECT count(*) FROM cms_posts;
```
