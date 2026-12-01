# VeroRun 实例约规集

一个实例一个目录。实例之间的差异靠目录隔离，**不靠文件名后缀**。

```
verorun-agent/
├── TEMPLATE.md      ← 全仓库唯一模板，新增实例照它写，不要复制
├── README.md
├── CHANGELOG.md
├── desktop/         ← 实例：塔卡投研桌面版（finance-desktop / context: desktop）
└── tarka.cn/        ← 实例：塔卡投研网站（VR_EDITION=tarka）
```

## 实例

| 目录 | 实例 | 校验 |
|---|---|---|
| `desktop/` | 塔卡投研桌面版，8 个角色 | 无脚本，人工核对 |
| `tarka.cn/` | 塔卡投研网站，10 个页面 + 14 个 Agent | `node tarka.cn/scripts/verify-specs.mjs` |

两个实例的 `USER.md` / `SOUL.md` / `TONE.md` / `TOOLS.md` / `MEMORY.md` 同名不同目录，各自服务自己的实例，互不覆盖。曾经存在的 `TOOLS.DESKTOP.md` 一类后缀配对已全部废除。

## 铁律

1. 无事实不写约束 —— 先 `FACT.md`，后 `NN-*.md`
2. 写不成断言的不写 —— "专业友好"不是约规
3. 指向不到生产对象的不写 —— 落不到页面/表/行号/slug，说明该业务不存在

详见 `TEMPLATE.md`。

## 与其他仓库的边界

- `verorun-code`：内核，定义 `kernel.AGENTS.md` / `editions/*.AGENTS.md` / `roles/*.yaml`，本仓库不修改。
- `verorun-workplace`：桌面壳，本仓库不修改。
- 本仓库是项目层补充，不覆盖上位安全规则，不新造 edition。

## 与运行时的接入点

本仓库的约规**不参与**内核四层装配，唯一例外是每个实例目录下的 `answer-contract.md`：

```
公共 agent_matrix/prompts/global_rule.md  +  <实例>/answer-contract.md
        ↓  deploy/apply_instance_rules.py
agent_prompts 中唯一的 rule/general 行（L2，追加到每个角色）
```

- `tarka.cn/answer-contract.md`（AQ-01..15）已接入 tarka.cn 生产库，L2 = 核心仓 `global_rule.md` + 本实例段，字符数随两份源文件版本变化，不记固定值。
- `desktop/answer-contract.md`（AN-01..16）未接入，桌面端按本地装配。
- 服务器 `.env` 的 `VR_INSTANCE_RULES` 指向 `tarka.cn/answer-contract.md`，`seed_prompts.py`
  在重写 L2 时会自动拼接，因此 admin 重启不会冲掉实例段。

其余文件（含各实例的 `_manifest.yaml`）是装配说明与核对依据，不直接注入运行时。
接入与治理路径见 `tarka.cn/GOVERNANCE.md`。
