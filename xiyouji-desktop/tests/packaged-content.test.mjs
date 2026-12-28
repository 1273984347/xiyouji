// T14④（W1570·L-32④ 清偿）：打包产物内容契约断言——产物必含 site/content/dataset/。
// 契约链：electron-builder extraResources 把 ../site 整目录映射进产物 resources/site，
// 主仓第 87 槽（check_content_publish）保证 ../site/content/dataset 与契约根同哈希。
// 本测试在打包源侧锁两环（不真跑 electron-builder——重下载且不在其测试面）：
//   ① extraResources 整取形态在位（映射缺失/被改断言即红）；
//   ② ../site/content/dataset 实存且关键端点非空（源缺文件即红）。
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, it } from 'node:test';

const DESKTOP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const REPO_ROOT = path.resolve(DESKTOP_ROOT, '..');
const BUILDER_CONFIG = path.join(DESKTOP_ROOT, 'electron-builder.yml');
const DATASET_DIR = path.join(REPO_ROOT, 'site', 'content', 'dataset');
const KEY_ENDPOINTS = [
  'chapters-metadata.json',
  'emotional-heatmap.json',
  'character-relationship-3d.json',
];

/** 从 electron-builder.yml 文本提取 extraResources 的 from→to 映射对（最小解析·契约锁形态）。 */
export function extractExtraResources(configText) {
  const pairs = [];
  let current = null;
  for (const line of configText.split(/\r?\n/)) {
    const from = /^(\s*)-\s+from:\s*(.+)$/.exec(line);
    if (from) {
      current = { from: from[2].trim().replace(/^["']|["']$/g, ''), indent: from[1].length };
      continue;
    }
    if (current) {
      const to = /^(\s*)to:\s*(.+)$/.exec(line);
      if (to && to[1].length === current.indent + 2) {
        current.to = to[2].trim().replace(/^["']|["']$/g, '');
        pairs.push({ from: current.from, to: current.to });
        current = null;
      }
    }
  }
  return pairs;
}

/** 契约断言本体（可对假映射注入负样本）。 */
export function assertDatasetShipped(pairs, datasetDir) {
  const hit = pairs.find(
    (p) => p.from.replace(/\\/g, '/').replace(/\/$/, '') === '../site' && p.to === 'site',
  );
  assert.ok(hit, 'extraResources 缺「../site -> site」整取映射 ⇒ 打包产物必缺站点内容');
  const entries = fs.readdirSync(datasetDir);
  assert.ok(entries.length >= 40, `dataset 镜像文件数异常：${entries.length}`);
  for (const name of KEY_ENDPOINTS) {
    const p = path.join(datasetDir, name);
    assert.ok(fs.existsSync(p), `关键数据端点缺失：${name}`);
    assert.ok(fs.statSync(p).size > 0, `关键数据端点为空：${name}`);
  }
}

describe('打包产物内容契约（T14④·L-32④）', () => {
  it('现役 electron-builder 配置通过契约断言（现网树）', () => {
    const configText = fs.readFileSync(BUILDER_CONFIG, 'utf8');
    assertDatasetShipped(extractExtraResources(configText), DATASET_DIR);
  });

  it('extraResources 不含 dataset 排除形态（防 ignore 断链）', () => {
    const configText = fs.readFileSync(BUILDER_CONFIG, 'utf8');
    const extraBlock = configText.slice(configText.indexOf('extraResources:'), configText.indexOf('publish:'));
    assert.ok(!/!.*dataset/.test(extraBlock), 'extraResources 出现 dataset 排除形态 ⇒ 打包产物必缺数据集');
  });

  it('映射被改成非整取时断言红（负样本自证）', () => {
    const fake = [{ from: 'generated/site', to: 'site' }];
    assert.throws(() => assertDatasetShipped(fake, DATASET_DIR), /整取映射/);
  });

  it('dataset 源目录为空时断言红（负样本自证）', () => {
    const fakeDir = fs.mkdtempSync(path.join(os.tmpdir(), 'xiyouji-pack-'));
    try {
      assert.throws(() => assertDatasetShipped([{ from: '../site', to: 'site' }], fakeDir), /文件数异常/);
    } finally {
      fs.rmSync(fakeDir, { recursive: true, force: true });
    }
  });
});
