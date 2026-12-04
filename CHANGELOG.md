# CHANGELOG

> 3.3.0 起目录重排：本文件历史条目中的旧文件名为当时真实路径，不再对应现在的文件。对照关系见 3.3.0 条目。

## 3.6.0 — 2026-12-04

- **实例改为 slug 寻址，域名退出目录结构。** 目录重排（`git mv`，历史保留）：`tarka.cn/` → `instances/tarka-site/`，`desktop/` → `instances/tarka-desktop/`。slug 取各实例 `_manifest.yaml` 的 `instance:` 字段；域名属实例事实，只写在 `_manifest.yaml` / `FACT.md` / 部署侧 `system_config`。换域名、加域名、一实例多域名都不改目录、不改脚本。
- `deploy/apply_instance_rules.py`：`--instance` 由「仓库根下的目录名」改为「`instances/<slug>/`」，移除"目录名即实例名"的枚举式校验；新增 `--rules <answer-contract.md 路径>`，仓外实例不必建目录。旧布局目录若仍存在，按旧布局执行并告警一个过渡期。
- `README.md` / `TEMPLATE.md` 改口径：新增「新增实例与换域名」对照表（新增实例建目录 / 换域名只改配置 / 仓外实例用 `--rules`），模板第 1 条铁律补"目录名不许用域名"，`FACT.md` 实例标识一栏补 slug 与多域名登记。
- 修正 README 记错的 L2 字符数：`tarka-site` 实为 3470（公共）+ 1106（实例）+ 分隔符 = **4584**，原记 4573（对应 1095 字符的旧版契约）。生产库是否已同步该版本待复核。
- `verify-specs.mjs` 仅改注释：根目录本就取 `import.meta.dirname` 上一级，与本实例 slug、域名无关，整目录搬家无需改脚本；迁移后 8/8 通过。
- **部署侧待办**：服务器 `.env` 的 `VR_INSTANCE_RULES` 需由 `tarka.cn/answer-contract.md` 改为 `instances/tarka-site/answer-contract.md`，否则下次重启会跳过实例段（日志出现 `Skip instance overlay`）。

## 3.5.0 — 2026-11-30

- **回答契约迁入实例目录，接入运行时 L2。** `tarka.cn/answer-contract.md`（AQ-01..15）与 `desktop/answer-contract.md`（AN-01..16）不再依赖核心仓 `global_rule.md`，实例文字留在本仓。
- 新增 `deploy/apply_instance_rules.py`：拼接「公共 `global_rule.md` + 实例 `answer-contract.md`」写入 `agent_prompts` 唯一的 `rule/general` 行；幂等、改前备份、支持 `--dry-run` / `--no-db`，并只读巡检角色 `system_prompt` 是否为「正文误存成路径」。
- 新增两份 `_manifest.yaml`（`tarka.cn/`、`desktop/`）：机器加载清单，按 3.3.0 的目录结构登记 runtime_chain、条款前缀、门禁与标记词。清单不参与运行时注入，只作装配与核对依据。
- `tarka.cn/` 的清单按 README §2 阅读顺序重排，条款前缀以 `00-全局硬边界.md`（HB-01..13）与 `12-安全与隐私同意.md`（PRIV / SEC / IP）为准；`AGENT_REGISTRY.md` 已废止，角色清单以生产库 14 个 active 为准。
- `desktop/` 的角色契约按 3.3.0 的小写文件名登记（`agents/ATHENA.md`、`agents/ops.md`、`agents/rs_*.md`），并补登 `BASELINE.md`（DR-01..07）。
- README 修正接入状态：此前写「本仓库内容未接入任何运行时」，实际 `tarka.cn/answer-contract.md` 已通过上述脚本进入 tarka.cn 生产库 L2（合计 4573 字符），服务器 `.env` 的 `VR_INSTANCE_RULES` 指向该文件。
- 装配实测：`tarka.cn` 3470 + 1095 = 4573 字符，`desktop` 3470 + 1639 = 5117 字符；`node tarka.cn/scripts/verify-specs.mjs` 8/8 通过。

## 3.4.0 — 2026-11-29

- **新增 M8 禁用话术门禁**：`scripts/verify-specs.mjs` 增加 `BANNED` 数组，对外宣传语出现在任何 `.md` 即校验失败（`BANNED_PHRASE`）。首条为首页标语，已做反向测试确认可拦截。
- 清除该标语全部记录：`tarka.cn/MEMORY.md` 删除整条"线上定位"话术；`tarka.cn/FACT.md` §2 首页标题改为"含对外宣传语，按 D-8 待整改（本册不转录）"，不再转录原文。
- `FACT.md` §7 新增 D-8，记录该标语为已知缺陷，指向整改。记录缺陷用编号，不复述原文。
- `GOVERNANCE.md` 校验项扩至 M1~M8，并修正 M1/M5 的过期描述（M1 实为全册 `.md`，M5 码表已在 `00` §7）。
- `GOVERNANCE.md` 1.1.0、`tarka.cn/README.md` 3.2.0；校验 8/8 通过。

## 3.3.0 — 2026-11-29

- **目录重排，废除文件名后缀式实例隔离。** 桌面端全部移入 `desktop/`，网站端全部留在 `tarka.cn/`；同名文件靠目录区分，不再有 `X.md` + `X.DESKTOP.md` 配对。
- 移动与改名（git mv，历史保留）：
  - `USER/SOUL/TONE/TOOLS/MEMORY/ONBOARDING.DESKTOP.md` → `desktop/` 并去后缀
  - `AGENT_REGISTRY.DESKTOP.md` → `desktop/AGENT_REGISTRY.md`
  - `TARKA_DESKTOP.PROJECT.md` → `desktop/PROJECT.md`；`TARKA_DESKTOP_BASELINE.md` → `desktop/BASELINE.md`
  - `agents/AGENT_DESKTOP_*.md` → `desktop/agents/<slug>.md`
  - `contracts/TARKA_DESKTOP_{CONTRACT,RESEARCH_FLOW}.md` → `desktop/contracts/{CONTRACT,RESEARCH_FLOW}.md`
  - `operations/DESKTOP_RUNBOOK.md` → `desktop/operations/RUNBOOK.md`；`quality/DESKTOP_*.md` → `desktop/quality/`
  - 根目录 `USER/SOUL/TONE/TOOLS/MEMORY.md`（原为网站端）→ `tarka.cn/`
- 根目录只保留 `README.md`、`CHANGELOG.md`、`TEMPLATE.md`，不再是任何实例的存放处。
- 新增 `TEMPLATE.md`：全仓库唯一模板，定义实例目录形态、必需文件、每份的必填段落、可选目录的启用条件、校验项与新增实例步骤。实例照它写，不复制。
- 修正全部相对引用：子目录内指上级目录改为 `../`，桌面端 12 个文件的旧名引用已批量收敛；悬空引用归零。
- `desktop/PROJECT.md` 去除对已删 `plans/TARKA_DESKTOP_PLAN.md` 的两处引用。
- 校验：`node tarka.cn/scripts/verify-specs.mjs` 7/7 通过。

## 3.2.0 — 2026-11-29

- 清理网站端与生产实例背离的约规：删除 `01-能力展示`、`05-内容与页面`、`06-输出与证据`、`07-人格与语气`、`10-可访问性`、`11-SEO` 六份，删除原因见 `tarka.cn/README.md` §8。
- 删除派生文档：`AGENT_REGISTRY.md`（主张 6 角色，生产库 14 个全 active）、`MULTI_FORM_MATRIX.md` 与 `TARKA_WEBSITE.PROJECT.md`（`official` 假设，实际 `VR_EDITION=tarka`）、`BOUNDARY_CORRECTION.md`（非约规）。
- 删除网站端旧章程与脚手架：`agents/AGENT_{MASTER,BUILDER,CONTENT,MEDIA,VERIFIER,SERVICE,BUSINESS,FINANCE,OPS}.md`、`contracts/SITE_BUILDER_CONTRACT.md`、`contracts/TARKA_WEBSITE_BRIEF.md`、`quality/{EVALS,QUALITY_GATES}.md`、`operations/RUNBOOK.md`、`templates/`、`plans/`、`prototypes/`、`data/`、`workflows/`。
- 失败码注册表从已删的 `06` 迁至 `00-全局硬边界` §7；`scripts/verify-specs.mjs` M5 改从 `00` 读取；HB-01…HB-13 编号与码集合不变。
- 网站册由 13 份收缩为 7 份 + 治理；桌面册 20 份保持不变。
- 校验：`node tarka.cn/scripts/verify-specs.mjs` 7/7 通过。

## 3.1.0 — 2026-11-28

- 明确产品为**单用户本机桌面应用，不是多租户平台**；无需注册或登录 `tarka.cn` / `agent.tarka.cn`。区分本机核心认证与网站账号，可选中继不承载网站登录或偏好同步。
- 记录新决策：目标将 `wechat_personal` 移出发行白名单。当前 YAML 仍包含、变更尚未执行，因此文档同时保留“当前 14 插件/目标 13 插件”，未虚写为已移除；增加实施后无残留插件和 UI/API 死入口的验收门。
- 主 Agent 默认显示名与自称改为**金牛**，内部 `athena` slug、角色文件、任务、handoff、工具、DAG 和审计关联保持不变；支持本机自定义显示名。
- 新增 `ONBOARDING.DESKTOP.md`：首次启用可跳过，首轮只问用户/助手称呼；未明确同意仅当前会话生效，同意后仅本机保存；onboarding 状态与长期偏好分离，支持修改、删除与恢复默认。
- 更新基线、项目规则、USER、SOUL/TONE、TOOLS/MEMORY、Registry、金牛与 Ops 章程、计划、质量门和运维手册；评测集增加身份/首次启用及插件移除目标门，共 67 条，仍为 `designed_not_run`。
- 本次仅更新 Spec 和受影响项静态复核，未执行白名单变更、首次启用开发或运行时测试。

## 3.0.0 — 2026-11-28

- 完成 VeroRun、verorun-workplace、verorun-agent-spec 三仓库静态复核，新增 `TARKA_DESKTOP_BASELINE.md`：记录 HEAD、真实职能、8 角色、14 插件、三条研究路径、桌面裁剪链与文档/代码漂移；未把静态阅读写成运行测试。
- 补齐桌面版运行约规：`SOUL.DESKTOP.md`、`TONE.DESKTOP.md`、`TOOLS.DESKTOP.md`、`MEMORY.DESKTOP.md`、`AGENT_REGISTRY.DESKTOP.md`。
- 新增 8 个 `agents/AGENT_DESKTOP_*.md` 角色章程，明确职责、输入输出、工具边界、失败与验收。
- 新增 `contracts/TARKA_DESKTOP_RESEARCH_FLOW.md`：区分 discuss、research/report、research/pipeline；显式 DAG 固定为 plan → collect → audit → 并行分析/估值 → risk → pm → compliance。
- 新增 `quality/DESKTOP_QUALITY_GATES.md`、`quality/DESKTOP_EVALS.md` 与 `operations/DESKTOP_RUNBOOK.md`；评测状态为 `designed_not_run`。
- 更新 `README.md`、`TARKA_DESKTOP.PROJECT.md`、`USER.DESKTOP.md`、`contracts/TARKA_DESKTOP_CONTRACT.md` 和 `plans/TARKA_DESKTOP_PLAN.md`，统一当前插件、仿真交易、终态、合规异常和完成声明口径。
- 本次未修改 VeroRun/workplace，未启动桌面/数据库/模型，未执行项目测试或安装包构建。

## 2.1.0 — 2026-11-27

- 新增**塔卡投研桌面版约规集**（finance-desktop）：
  - `TARKA_DESKTOP.PROJECT.md` — 三端架构铁律（桌面零对外监听/服务器只做闸门/授权在本机）、证书与密钥纪律（2026-11-27 全仓审计结论：git 内容与历史零证书）、移动端边界（BFF 唯一入口/SW 缓存红线/配对闸）、FIN 系列执行口径、CMS 动态页纪律（含 upsert 整行覆盖陷阱）。
  - `USER.DESKTOP.md` — `context: desktop` 授权（data_scope=own、can_trade=false 永久禁止、local_authority=true）。
  - `contracts/TARKA_DESKTOP_CONTRACT.md` — 交付物验收门 + TP-2026-1127 连通契约（红线一票否决）+ 投研输出三要素 + 变更纪律。
- 依据：TP-2026-1127 三方连通测试报告与修复实施（中继注册/BFF cherry-pick/SIGTERM 修复/UI 上传链打通）。
- 更新 README 阅读顺序与目录。

## 2.0.5 — 2026-11-24

- 明确编排关系：内容生成由 Athena 派发 Content；Builder 不自行转派、不直接调用 Content。
- Builder 缺内容返回 `needs_content` 给 Athena，Content 产出 `content_id` 后经 Athena 回传 Builder。
- 更新项目规则、Site Builder 合同、Builder/Master/Content 章程、边界修正说明与评测用例。

## 2.0.4 — 2026-11-24

- **重大口径修正**：Site Builder 不生成内容。内容只能由 Content/内容中心生产；Builder 只做页面/区块/导航/布局/内容引用/发布检查。
- 新增 `BOUNDARY_CORRECTION.md`，记录该错误对既有 A/D 组测试归因的影响。
- 更新项目规则、Site Builder 合同、Builder 章程、质量门禁、评测用例：Builder 写文案/SEO 描述必须 `not_permitted` 并转 Content。

## 2.0.3 — 2026-11-24

- 新增 plans/MARKDOWN_DROP_PUBLISH.md：Agent 直接投递 .md 的发布管线，区分内部 docs 容器与 tarka.cn 公网文章两条轨道。

## 2.0.2 — 2026-11-24

- 新增 	emplates/ Agent Spec Kit：表单/发行版、USER、SOUL、TONE、AGENTS.default、角色章程、领域合同、门禁、评测、注册表、版本计划、CHANGELOG 模板。
- 新增 plans/TARKA_DESKTOP_PLAN.md：按 inance-desktop 真实 8 角色与 FIN-01…FIN-16 规划桌面端塔卡投研。

## 2.0.1 — 2026-11-24

- 明确开发文档与运行期文档边界：仓库根 `AGENTS.md`、`agent_matrix/ARCHITECTURE.md`、`agent_matrix/README.md` 仅供开发者，禁止注入运行期 Agent。
- 运行期加载链固定为 `kernel.AGENTS.md` L1 → `editions/<edition>.AGENTS.md` L2 → `AGENTS.default.md` → `roles/*.yaml` + `prompts/*` → `USER.md` → `SOUL.md`。

## 2.0.0 — 2026-11-24

按 `D:\projects\verorun-code` 真实仓库校正：

- 删除误导性的根 `AGENTS.md`，改为 `TARKA_WEBSITE.PROJECT.md`，明确继承 `agent_matrix/kernel.AGENTS.md` L1，不替代仓库根施工铁律。
- 按 `agent_matrix/roles/*.yaml` 重写角色映射：Builder 只允许 `sb_*` 只读 + 草稿写；**publish/version_restore 不向 Agent 开放**。
- `USER.md` 改为真实 YAML schema：`context: site`、`identity.domain`、`grants.can_publish: false`。
- `SOUL.md` 恢复使命/价值排序；新增 `TONE.md` 放语气。
- 补充 `AGENTS.default.md` 的“内容中心生产内容、site builder 生成页面、区块只引用内容 ID、禁止独立页面/路由/静态 HTML”。
- 补充 L1 `NT-01…NT-12` 引用，避免重复造规则。
- 多形态矩阵改为真实 editions：`official`、`finance-desktop`、`research-desktop`；其他形态待部署确认。

## 1.0.1 — 2026-11-24

- 增加 `MULTI_FORM_MATRIX.md` 与 `agents/AGENT_SERVICE.md`。

## 1.0.0 — 2026-11-24

- 初版 tarka.cn 网站 Agent 文档（测试视角草案，已被 2.0.0 校正）。
