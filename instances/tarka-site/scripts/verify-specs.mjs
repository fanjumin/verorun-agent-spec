#!/usr/bin/env node
/**
 * 实例约规集机械校验（当前实例：tarka-site / 域名 tarka.cn）
 * 对应 GOVERNANCE.md §6 的 M1~M7，只管一致性，不管语义正确性。
 *
 * 用法：node instances/tarka-site/scripts/verify-specs.mjs [--json]
 * 根目录取脚本自身所在目录的上一级，与本实例的 slug、域名无关；整目录搬家无需改本文件。
 * 退出码：0 全通过；1 存在失败项
 */

import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..');
const TODAY = new Date(new Date().toISOString().slice(0, 10));

const HEADER_RE =
  /^> 版本：(\d+\.\d+\.\d+) · 最后复核：(\d{4}-\d{2}-\d{2}) · 责任人：(.+?) · 失效期：(\d{4}-\d{2}-\d{2})$/;

const VAGUE = ['尽量', '注意', '酌情', '合理把握', '适当'];

const ALLOW_CODES = new Set([
  'completed', 'failed', 'blocked',
  'designed_not_run', 'expired', 'deprecated',
]);

const specFiles = fs
  .readdirSync(ROOT)
  .filter((f) => /^\d{2}-[\s\S]*\.md$/.test(f))
  .sort();

// 治理头与一致性校验覆盖 L2 宪法本体。宪法不在 NN-*.md 命名里，
// 但它是唯一进 agent_prompts 的实例文本，漏扫等于最该查的一份没查。
const allDocs = ['GOVERNANCE.md', 'SITE_CONSTITUTION.md', ...specFiles].filter((f) =>
  fs.existsSync(path.join(ROOT, f))
);

const results = [];
const add = (id, ok, msg) => results.push({ id, ok, msg });

const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');

// ── M1 治理头 ──────────────────────────────────────────────
const headers = new Map();
const badHeader = [];
for (const f of allDocs) {
  let m = null;
  for (const line of read(f).split('\n').slice(0, 6)) {
    const hit = line.trim().match(HEADER_RE);
    if (hit) { m = hit; break; }
  }
  if (m) headers.set(f, { version: m[1], reviewed: m[2], owner: m[3], expires: m[4] });
  else badHeader.push(f);
}
add('M1', badHeader.length === 0,
  badHeader.length ? `治理头缺失或格式不符: ${badHeader.join(', ')}` : `治理头齐全 ${headers.size}/${allDocs.length}`);

// ── M2 失效期 ──────────────────────────────────────────────
const expired = [];
for (const [f, h] of headers) {
  if (new Date(h.expires) < TODAY) expired.push(`${f}(失效期 ${h.expires})`);
}
add('M2', expired.length === 0,
  expired.length ? `已过期: ${expired.join(', ')}` : `全部未过期`);

// ── M3 交叉引用 ────────────────────────────────────────────
const dangling = [];
for (const f of allDocs) {
  const text = read(f);
  const refs = text.match(/\b\d{2}-[^\s`）)]*\.md\b/g) || [];
  for (const r of new Set(refs)) {
    if (!fs.existsSync(path.join(ROOT, r))) dangling.push(`${f} -> ${r}`);
  }
}
add('M3', dangling.length === 0,
  dangling.length ? `悬空引用: ${dangling.join('; ')}` : `交叉引用全部有效`);

// ── M4 HB 编号连续 ─────────────────────────────────────────
const hbFile = specFiles.find((f) => f.startsWith('00-'));
let hbOk = true, hbMsg = '未找到 00 文件';
if (hbFile) {
  const nums = [...read(hbFile).matchAll(/HB-(\d+)/g)].map((m) => Number(m[1]));
  const uniq = [...new Set(nums)].sort((a, b) => a - b);
  const missing = [];
  for (let i = 1; i <= (uniq.at(-1) ?? 0); i++) if (!uniq.includes(i)) missing.push(i);
  hbOk = missing.length === 0;
  hbMsg = hbOk ? `HB-01..HB-${String(uniq.at(-1)).padStart(2, '0')} 连续` : `缺号: HB-${missing.join(', HB-')}`;
}
add('M4', hbOk, hbMsg);

// ── M5 失败码已注册 ────────────────────────────────────────
const codeFile =
  specFiles.find((f) => f.startsWith('00-')) || specFiles.find((f) => f.startsWith('06-'));
const registered = new Set(ALLOW_CODES);
if (codeFile) {
  const text = read(codeFile);
  const sec = text.match(/## [^\n]*失败语义[^\n]*\n([\s\S]*?)(?=\n## |$)/);
  const block = sec ? sec[1] : '';
  for (const m of block.matchAll(/`([^`]+)`/g)) {
    registered.add(m[1].replace(/\(.*$/, '').trim());
  }
}
const isCode = (t) =>
  /^[A-Z][A-Z0-9_]{3,}$/.test(t) ||
  /^(needs_|not_|unavailable|attachment_|boundary_)/.test(t);
const unregistered = [];
for (const f of allDocs) {
  for (const m of read(f).matchAll(/`([^`]+)`/g)) {
    const t = m[1].trim();
    if (!isCode(t)) continue;
    if (t.includes('(')) continue;
    if (!registered.has(t)) unregistered.push(`${t} (${f})`);
  }
}
const uniqUnreg = [...new Set(unregistered)];
add('M5', uniqUnreg.length === 0,
  uniqUnreg.length ? `未注册码: ${uniqUnreg.join('; ')}` : `全部 ${registered.size} 个码已注册`);

// ── M6 不可判定措辞 ────────────────────────────────────────
const vagueHits = [];
for (const f of allDocs) {
  // 这三份本身在定义或引述禁令词，不作为违规样本
  if (f === hbFile || f === 'GOVERNANCE.md' || f === 'SITE_CONSTITUTION.md') continue;
  const lines = read(f).split('\n');
  lines.forEach((line, i) => {
    for (const v of VAGUE) {
      if (line.includes(v)) vagueHits.push(`${f}:${i + 1} "${v}"`);
    }
  });
}
add('M6', vagueHits.length === 0,
  vagueHits.length ? `不可判定措辞: ${vagueHits.join('; ')}` : `无不可判定措辞`);

// ── M7 禁用路径 ────────────────────────────────────────────
const forbidden = [];
for (const f of allDocs) {
  const lines = read(f).split('\n');
  lines.forEach((line, i) => {
    if (!line.includes('/pricing')) return;
    if (line.includes('不可用') || line.includes('禁') || line.includes('拦截') || line.includes('历史') || line.includes('旧路径')) return; // 允许说明性提及
    forbidden.push(`${f}:${i + 1} ${line.trim().slice(0, 60)}`);
  });
}
add('M7', forbidden.length === 0,
  forbidden.length ? `禁用路径: ${forbidden.join('; ')}` : `无禁用路径`);

// ── M8 禁用话术 ────────────────────────────────────────────
// 对外宣传语不得进入约规集。新增条目只往这里加，不在文档里解释为何例外。
const BANNED = [
  '反方把话说完', // 首页标语，2026-11-29 起禁止再出现于任何文档
];
const bannedHits = [];
for (const f of fs.readdirSync(ROOT).filter((x) => x.endsWith('.md'))) {
  read(f).split('\n').forEach((line, i) => {
    for (const w of BANNED) {
      if (line.includes(w)) bannedHits.push(`${f}:${i + 1}`);
    }
  });
}
add('M8', bannedHits.length === 0,
  bannedHits.length ? `禁用话术: ${bannedHits.join(', ')}` : `无禁用话术`);

// ── 输出 ───────────────────────────────────────────────────
if (process.argv.includes('--json')) {
  console.log(JSON.stringify(results, null, 2));
} else {
  for (const r of results) {
    console.log(`${r.ok ? '[PASS]' : '[FAIL]'} ${r.id}  ${r.msg}`);
  }
  const failed = results.filter((r) => !r.ok).length;
  console.log(`\n合计 ${results.length - failed} 通过 / ${failed} 失败`);
}
process.exit(results.some((r) => !r.ok) ? 1 : 0);
