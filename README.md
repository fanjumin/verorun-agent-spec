# VeroRun 实例约规集

一个实例一个目录，全部收在 `instances/` 下，目录名是 **slug**。实例之间的差异靠目录隔离，**不靠文件名后缀**。

```
verorun-agent-spec/
├── TEMPLATE.md      ← 全仓库唯一模板，新增实例照它写，不要复制
├── README.md
├── CHANGELOG.md
├── deploy/          ← 装配脚本（按 slug 寻址）
└── instances/
    ├── tarka-site/       ← 实例：塔卡投研官网（域名 tarka.cn，VR_EDITION=tarka）
    └── tarka-desktop/    ← 实例：塔卡投研桌面（finance-desktop，context: desktop）
```

**目录名不是域名。** slug 取该实例 `_manifest.yaml` 的 `instance:` 字段，是稳定标识；域名属于实例事实，写在 `_manifest.yaml` / `FACT.md` / `system_config` 里。换域名、加域名、一个实例挂多个域名，都不需要改目录、改脚本、改本仓任何文件。

## 实例

| slug | 实例 | 校验 |
|---|---|---|
| `instances/tarka-site/` | 塔卡投研官网，10 个页面 + 14 个 Agent | `node instances/tarka-site/scripts/verify-specs.mjs` |
| `instances/tarka-desktop/` | 塔卡投研桌面版，8 个角色 | 无脚本，人工核对 |

两个实例的 `USER.md` / `SOUL.md` / `TONE.md` / `TOOLS.md` / `MEMORY.md` 同名不同目录，各自服务自己的实例，互不覆盖。曾经存在的 `TOOLS.DESKTOP.md` 一类后缀配对已全部废除。

## 新增实例与换域名

| 操作 | 做什么 | 不做什么 |
|---|---|---|
| 新增实例 | 建 `instances/<新 slug>/`，照 `TEMPLATE.md` 写，在实例表加一行 | 不改 `deploy/`、不改其他实例目录 |
| 换域名 | 改该实例 `_manifest.yaml` 的入口、`FACT.md`、部署侧 `system_config` | 不改目录名、不改脚本 |
| 一实例多域名 | 同上，在 `FACT.md` 逐域名登记入口与状态码 | 不复制实例目录 |
| 仓外实例 | `--rules <answer-contract.md 路径>` 注入 | 不建目录、不进本仓 |

slug 一旦定下不再改：它既是 `instances/` 下的目录名，也是 `--instance` 的取值，改名等于换实例。

## 铁律

1. 无事实不写约束 —— 先 `FACT.md`，后 `NN-*.md`
2. 写不成断言的不写 —— "专业友好"不是约规
3. 指向不到生产对象的不写 —— 落不到页面/表/行号/slug，说明该业务不存在

详见 `TEMPLATE.md`。

## 与其他仓库的边界

- `VeroRun`：内核，定义 `kernel.AGENTS.md` / `editions/*.AGENTS.md` / `roles/*.yaml`，本仓库不修改。
- `verorun-workplace`：桌面壳，本仓库不修改。
- 本仓库是项目层补充，不覆盖上位安全规则，不新造 edition。

## 与运行时的接入点

本仓库的约规**不参与**内核四层装配，唯一例外是每个实例目录下的 `answer-contract.md`：

```
公共 agent_matrix/prompts/global_rule.md  +  instances/<slug>/answer-contract.md
        ↓  deploy/apply_instance_rules.py --instance <slug>
agent_prompts 中唯一的 rule/general 行（L2，追加到每个角色）
```

- `instances/tarka-site/answer-contract.md`（AQ-01..15）已接入 tarka.cn 生产库。L2 = 核心仓 `global_rule.md` + 本实例段，字符数随两份源文件版本变化，**不记固定值**。
- `instances/tarka-desktop/answer-contract.md`（AN-01..16）未接入，桌面端按本地装配。
- 服务器 `.env` 的 `VR_INSTANCE_RULES` 指向 `instances/tarka-site/answer-contract.md`，`seed_prompts.py`
  在重写 L2 时会自动拼接，因此 admin 重启不会冲掉实例段。

仓外实例（不进本仓）用 `--rules <answer-contract.md 路径>`，不必为它建目录。

其余文件（含各实例的 `_manifest.yaml`）是装配说明与核对依据，不直接注入运行时。
接入与治理路径见 `instances/tarka-site/GOVERNANCE.md`。
