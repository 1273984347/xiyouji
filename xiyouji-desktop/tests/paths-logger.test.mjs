// paths-logger.test.mjs — W1511 桌面端纯函数单测（paths.cjs / logger.cjs）
// 运行：cd xiyouji-desktop && node --test
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after, describe, it } from 'node:test';

import paths from '../src/paths.cjs';
import loggerModule from '../src/logger.cjs';

const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'xiyouji-desktop-paths-'));

after(() => fs.rmSync(TMP, { recursive: true, force: true }));

function withResourcesPath(value, fn) {
  const had = Object.prototype.hasOwnProperty.call(process, 'resourcesPath');
  const prev = process.resourcesPath;
  process.resourcesPath = value;
  try {
    return fn();
  } finally {
    if (had) process.resourcesPath = prev;
    else delete process.resourcesPath;
  }
}

describe('paths.cjs · 内容根与内容版本', () => {
  it('开发态内容根指向仓库根 site 且目录实存', () => {
    const root = paths.resolveContentRoot({ isPackaged: false });
    assert.equal(root, paths.DEV_CONTENT_ROOT);
    assert.ok(root.endsWith(path.join('xiyouji', 'site')) || root.endsWith(`${path.sep}site`));
    assert.equal(fs.existsSync(root), true);
  });

  it('打包态内容根 / content-version 路径落到 resourcesPath', () => {
    withResourcesPath(TMP, () => {
      assert.equal(paths.resolveContentRoot({ isPackaged: true }), path.join(TMP, 'site'));
      assert.equal(paths.resolveContentVersionPath({ isPackaged: true }), path.join(TMP, 'content-version.json'));
    });
  });

  it('打包态：content-version.json 正常解析 / 数组 / 坏 JSON / 缺失均回落默认', () => {
    withResourcesPath(TMP, () => {
      const app = { isPackaged: true };
      const file = path.join(TMP, 'content-version.json');

      fs.writeFileSync(file, JSON.stringify({ contentBatch: 'W1511', contentDate: '2026-12-19' }), 'utf8');
      assert.deepEqual(paths.resolveContentVersion(app), { contentBatch: 'W1511', contentDate: '2026-12-19' });

      fs.writeFileSync(file, '[]', 'utf8');
      assert.deepEqual(paths.resolveContentVersion(app), { contentBatch: 'dev' });

      fs.writeFileSync(file, '{broken', 'utf8');
      assert.deepEqual(paths.resolveContentVersion(app), { contentBatch: 'dev' });

      fs.rmSync(file);
      assert.deepEqual(paths.resolveContentVersion(app), { contentBatch: 'dev' });
    });
  });
});

describe('logger.cjs · 文件日志单文件轮转与失败静默', () => {
  it('写入 logs/main.log，log/warn/error/logError 分级落盘并格式化 Error', () => {
    const userData = path.join(TMP, 'user-a');
    const logger = loggerModule.createLogger({ getPath: () => userData });
    assert.equal(logger.file, path.join(userData, 'logs', 'main.log'));

    logger.log('启动', { a: 1 });
    logger.warn('注意');
    logger.error('失败');
    logger.logError('上下文', new Error('boom'));

    const text = fs.readFileSync(logger.file, 'utf8');
    assert.match(text, /\[INFO\] 启动 \{"a":1\}/);
    assert.match(text, /\[WARN\] 注意/);
    assert.match(text, /\[ERROR\] 失败/);
    assert.match(text, /\[ERROR\] 上下文: Error: boom/);
  });

  it('同一 userData 再次创建 ⇒ 截断（单次运行轮转）', () => {
    const userData = path.join(TMP, 'user-b');
    const first = loggerModule.createLogger({ getPath: () => userData });
    first.log('OLD-RUN');
    const second = loggerModule.createLogger({ getPath: () => userData });
    assert.equal(fs.readFileSync(second.file, 'utf8'), '');
    second.log('NEW-RUN');
    assert.match(fs.readFileSync(second.file, 'utf8'), /NEW-RUN/);
  });

  it('app.getPath 抛错 ⇒ 日志器降级为空文件且所有方法不抛', () => {
    const logger = loggerModule.createLogger({
      getPath: () => {
        throw new Error('no userData');
      },
    });
    assert.equal(logger.file, '');
    assert.doesNotThrow(() => {
      logger.log('x');
      logger.warn('y');
      logger.error('z');
      logger.logError('ctx', new Error('e'));
    });
  });
});
