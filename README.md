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

**当前状态：本仓库内容未接入任何运行时。** 服务器、数据库、桌面安装包均未包含这里的任何文件，接入路径见 `tarka.cn/GOVERNANCE.md`。
