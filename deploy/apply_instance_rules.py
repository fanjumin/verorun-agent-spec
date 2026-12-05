#!/usr/bin/env python3
"""实例级 L2 规则装配：公共规则 + 实例回答契约 → agent_prompts(rule/general)。

背景
----
运行期 L2 只认 `agent_prompts` 中唯一一条 `prompt_type='rule' AND domain='general'`
（受唯一索引 idx_ap_rule_general 约束）。核心仓的 `global_rule.md` 是公共部分，
实例专属部分放在本仓 `instances/<slug>/answer-contract.md`。本脚本负责把两者拼接后
写入那一行，使实例文字不必写进核心仓。

拼接顺序：公共在前，实例在后（实例可覆盖公共的表述）。

自 2026-12-05 起，实例段由两部分组成，顺序为：
  公共规则 global_rule.md  →  实例宪法 instances/<slug>/NN-*.md（按编号）  →  回答契约 answer-contract.md
2026-12-04 核心仓删掉 agent_matrix/editions/tarka.AGENTS.md 后，站点宪法只存在于本仓，
render_agents_md.py 不再可能把它写进 rule/general，故由本脚本补上这段通道。
不需要时加 --no-constitution。

实例标识
--------
实例一律按 **slug** 寻址，目录为 `instances/<slug>/`，slug 取该实例 `_manifest.yaml`
的 `instance:` 字段。域名只是实例的事实内容，不参与寻址——换域名不需要改目录、
不需要改脚本、不需要改本仓任何文件。

现有 slug：
  tarka-site       塔卡投研官网（VR_EDITION=tarka / official 档，域名 tarka.cn）
  tarka-desktop    塔卡投研桌面（VR_EDITION=finance-desktop）

用法
----
  python deploy/apply_instance_rules.py --instance tarka-site
  python deploy/apply_instance_rules.py --instance tarka-desktop
  python deploy/apply_instance_rules.py --instance tarka-desktop --dry-run
  python deploy/apply_instance_rules.py --instance tarka-desktop --no-db
  python deploy/apply_instance_rules.py --rules /任意/路径/answer-contract.md   # 仓外实例

环境变量（与 deploy/scripts/render_agents_md.py 同口径）：
  PG_HOST PG_PORT PG_DB PG_USER PG_PASSWORD
  VR_CORE_REPO   核心仓根目录；未设置时按候选路径自动探测（可用 --core 覆盖）

退出码：0 成功；2 输入缺失；3 拼接为空；4 数据库失败。
"""
import argparse
import os
import sys

SPEC_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEP = '\n\n---\n\n'
PUBLIC_RULES = os.path.join('agent_matrix', 'prompts', 'global_rule.md')
INSTANCE_RULES = 'answer-contract.md'
INSTANCES_DIR = 'instances'
# 实例宪法：instances/<slug>/ 下形如 00-全局硬边界.md / 02-订阅授权规约.md 的编号文档。
# 2026-12-04 核心仓把实例宪法迁出（删 agent_matrix/editions/tarka.AGENTS.md）后，
# render_agents_md.py 只认核心仓的 editions/<EDITION>.AGENTS.md，这些条款失去了
# 运行期通道 —— 本脚本按编号顺序把它们拼进同一条 rule/general，补回这条通道。
CONSTITUTION_GLOB = '[0-9][0-9]-*.md'

# 核心仓候选路径：按存在 global_rule.md 者自动探测，避免写死单一机器路径。
CORE_CANDIDATES = [
    r'D:/projects/verorun-code',
    r'D:/Sites/VeroRun',
]


def resolve_core_root(explicit=None):
    """显式 --core > VR_CORE_REPO > 候选中首个含 global_rule.md 者。"""
    candidates = ([explicit] if explicit else []) + [os.environ.get('VR_CORE_REPO')] + CORE_CANDIDATES
    for c in candidates:
        if c and os.path.isfile(os.path.join(c, PUBLIC_RULES)):
            return c
    return explicit or os.environ.get('VR_CORE_REPO') or CORE_CANDIDATES[0]


def resolve_instance(name):
    """slug → 实例目录。

    返回 (实例目录, 提示语或 None, 错误或 None)。查找顺序：
      1. instances/<slug>/           ← 唯一正式布局
      2. <slug>/                     ← 2026-12-04 之前的旧布局，兼容一个过渡期
    """
    slug = (name or '').strip().strip('/\\')
    if not slug:
        return None, None, 'empty instance name'
    current = os.path.join(SPEC_ROOT, INSTANCES_DIR, slug)
    if os.path.isdir(current):
        return current, None, None
    legacy = os.path.join(SPEC_ROOT, slug)
    if os.path.isdir(legacy):
        return legacy, ('旧布局 %s/ 已废弃，请改用 instances/%s/（本次按旧布局执行）'
                        % (slug, slug)), None
    return None, None, 'unknown instance: %s（应为 instances/<slug>/）' % slug


def resolve_rules_path(rules):
    """仓外实例：直接给 answer-contract.md 的绝对或相对路径。"""
    path = os.path.abspath(rules)
    if not os.path.isfile(path):
        return None, 'rules file not found: %s' % path
    return path, None


def instance_constitution(ins_dir):
    """实例目录下的编号宪法文件（00-/02-/03-… ），按文件名升序。

    只认 NN-*.md：FACT.md / GOVERNANCE.md / MEMORY.md / AUDIT-*.md 是事实册与治理记录，
    不是对模型的行为约束，拼进全局规则只会稀释 prompt。
    """
    if not ins_dir or not os.path.isdir(ins_dir):
        return []
    import fnmatch
    names = sorted(n for n in os.listdir(ins_dir)
                   if fnmatch.fnmatch(n, CONSTITUTION_GLOB))
    return [os.path.join(ins_dir, n) for n in names]


def build(core_root, ins_path, extras=()):
    """返回 (拼接内容, 公共段长度, 实例段长度)；输入缺失返回 (None, 0, 0)。

    顺序：公共规则 → 实例宪法（编号序）→ 实例回答契约（契约最后，可覆盖前面表述）。
    """
    pub_path = os.path.join(core_root, PUBLIC_RULES)
    missing = [p for p in (pub_path, ins_path) if not os.path.isfile(p)]
    if missing:
        for p in missing:
            print('[apply] missing: %s' % p, file=sys.stderr)
        return None, 0, 0
    with open(pub_path, encoding='utf-8') as f:
        pub = f.read().strip()
    with open(ins_path, encoding='utf-8') as f:
        ins = f.read().strip()
    const_parts = []
    for p in extras:
        if not os.path.isfile(p):
            print('[apply] missing constitution: %s' % p, file=sys.stderr)
            continue
        with open(p, encoding='utf-8') as f:
            body = f.read().strip()
        if body:
            const_parts.append(body)
    const = SEP.join(const_parts)
    if not pub and not ins and not const:
        print('[apply] all parts empty, refuse to write', file=sys.stderr)
        return None, 0, 0
    return SEP.join(p for p in (pub, const, ins) if p) + '\n', len(pub), len(const) + len(ins)


def connect():
    import psycopg2
    return psycopg2.connect(
        host=os.environ.get('PG_HOST', '127.0.0.1'),
        port=os.environ.get('PG_PORT', '5432'),
        dbname=os.environ.get('PG_DB', 'appdb'),
        user=os.environ.get('PG_USER', 'app'),
        password=os.environ.get('PG_PASSWORD', ''),
        connect_timeout=10,
    )


def sync_db(content, instance, backup_dir=None):
    try:
        conn = connect()
    except Exception as exc:
        print('[apply] DB connect failed: %s' % exc, file=sys.stderr)
        return 4
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, content FROM agent_prompts "
                        "WHERE prompt_type='rule' AND domain='general' "
                        "ORDER BY version DESC, id DESC LIMIT 1")
            row = cur.fetchone()
            if row:
                old_id, old = row
                if (old or '') == content:
                    print('[apply] unchanged: agent_prompts id=%s' % old_id)
                    return 0
                if backup_dir:
                    os.makedirs(backup_dir, exist_ok=True)
                    path = os.path.join(backup_dir, 'rule-general-before-%s.txt' % instance)
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(old or '')
                    print('[apply] backup: %s (%d chars)' % (path, len(old or '')))
                cur.execute("UPDATE agent_prompts SET content=%s, updated_at=NOW() WHERE id=%s",
                            (content, old_id))
                print('[apply] updated: agent_prompts id=%s (%d chars)' % (old_id, len(content)))
            else:
                cur.execute("INSERT INTO agent_prompts "
                            "(name, slug, version, content, prompt_type, domain, priority, is_active) "
                            "VALUES ('Global Rule', 'global-rule', 1, %s, 'rule', 'general', 100, TRUE)",
                            (content,))
                print('[apply] inserted: rule/general (%d chars)' % len(content))
        conn.commit()
        return 0
    except Exception as exc:
        conn.rollback()
        print('[apply] DB sync failed: %s' % exc, file=sys.stderr)
        return 4
    finally:
        conn.close()


def audit_role_pointers():
    """只读巡检：system_prompt 应为 prompts/*.md 路径，正文误存会让角色跑错基座。"""
    try:
        conn = connect()
    except Exception:
        return
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT slug, length(COALESCE(system_prompt,'')), "
                        "left(COALESCE(system_prompt,''), 40) FROM agent_matrix "
                        "WHERE is_active=1 ORDER BY slug")
            rows = cur.fetchall()
    except Exception as exc:
        print('[apply] audit skipped: %s' % exc, file=sys.stderr)
        return
    finally:
        conn.close()
    bad = [(s, n) for s, n, v in rows
           if v and not v.startswith('prompts/') and ('\n' in v or n > 400)]
    empty = [s for s, n, v in rows if not v]
    print('[apply] roles=%d  body-instead-of-path=%d  empty=%d'
          % (len(rows), len(bad), len(empty)))
    for slug, n in bad:
        print('  !! %-16s system_prompt 存的是正文（%d 字符），应为 prompts/*.md 路径' % (slug, n))
    for slug in empty:
        print('  -- %-16s system_prompt 为空，该角色无基座提示' % slug)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--instance', help='实例 slug，对应 instances/<slug>/（与 --rules 二选一）')
    ap.add_argument('--rules', help='仓外实例：answer-contract.md 的路径（与 --instance 二选一）')
    ap.add_argument('--core', default=None, help='核心仓根目录，默认自动探测')
    ap.add_argument('--dry-run', action='store_true', help='只拼接并打印摘要，不写库')
    ap.add_argument('--no-db', action='store_true', help='不写库，也不巡检')
    ap.add_argument('--no-audit', action='store_true', help='写库但不巡检角色指针')
    ap.add_argument('--no-constitution', action='store_true',
                    help='不拼实例编号宪法（00-/02-… ），只拼公共规则 + 回答契约')
    args = ap.parse_args()

    if bool(args.instance) == bool(args.rules):
        print('[apply] 需要且只能给一个：--instance <slug> 或 --rules <path>', file=sys.stderr)
        return 2

    if args.rules:
        ins_path, err = resolve_rules_path(args.rules)
        if err:
            print('[apply] %s' % err, file=sys.stderr)
            return 2
        label = os.path.splitext(os.path.basename(os.path.dirname(ins_path)))[0] or 'external'
        extras = []
    else:
        ins_dir, notice, err = resolve_instance(args.instance)
        if err:
            print('[apply] %s' % err, file=sys.stderr)
            return 2
        if notice:
            print('[apply] WARN %s' % notice, file=sys.stderr)
        ins_path = os.path.join(ins_dir, INSTANCE_RULES)
        label = args.instance.strip().strip('/\\')
        extras = [] if args.no_constitution else instance_constitution(ins_dir)

    core_root = resolve_core_root(args.core)
    print('[apply] core=%s' % core_root)
    if extras:
        print('[apply] constitution: %d 份（%s）'
              % (len(extras), ', '.join(os.path.basename(p) for p in extras)))
    content, pub_len, ins_len = build(core_root, ins_path, extras)
    if content is None:
        return 2
    if not content.strip():
        return 3

    print('[apply] instance=%s  public=%d chars  instance=%d chars  total=%d chars'
          % (label, pub_len, ins_len, len(content)))
    print('[apply] rules=%s' % ins_path)
    if args.dry_run or args.no_db:
        print('[apply] dry-run: 未写库')
        return 0

    rc = sync_db(content, label, backup_dir=os.path.join(SPEC_ROOT, 'deploy', 'backup'))
    if rc == 0 and not args.no_audit:
        audit_role_pointers()
    return rc


if __name__ == '__main__':
    sys.exit(main())
