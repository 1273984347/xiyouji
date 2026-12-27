"""test_w1554_chart_stability.py — 第 43 槽 waitStable 采样饥饿假红根修测试（W1554）

实证场景（2026-12-27 CI run 52173778148）：en/character-relationship-3d.html 报
`dom-unstable samples=2` —— CI 并发高峰下 page.evaluate 每次阻塞数秒，3s 预算内只完成
2 次采样，而旧判据要连续 3 次同签名 ⇒ 即便 DOM 静止也必假红。

本文件用「人为延迟 page.evaluate」在真 Chromium 上确定性复现该条件，验证：
  1. 静态 DOM + 慢 IPC（2 样本、首尾跨度 ≥ 预算、0 报错、0 差异）⇒ stable:true（原 bug 复现位转绿）
  2. 动态 DOM（持续增加 SVG rect）+ 同样慢 IPC ⇒ stable:false（真变化不放宽）
  3. 纯函数 decideStability 边界矩阵（final=false 不走跨度兜底 / 自定义阈值口径）
"""
import json
import pathlib
import shutil
import subprocess

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
NODE = shutil.which("node")


def _run_node(script: str, timeout: int = 120):
    return subprocess.run(["node", "-e", script], cwd=str(ROOT), capture_output=True, text=True, timeout=timeout, encoding="utf-8")


@pytest.mark.skipif(NODE is None, reason="node 不可用")
def test_decide_stability_pure_matrix():
    js = r"""
const m = require('./scripts/check_chart_values.js');
const out = [];
const cases = [
  // 预算跨度改 5000ms：3.5s 跨度不再满足兜底
  { trace: [{t:0,sig:'7'},{t:3500,sig:'7'}], th: { maxStableMs: 5000 }, final: true, wantStable: false },
  // 预算跨度 3000ms 下 2 样本满 3.2s 且一致 ⇒ 兜底放行
  { trace: [{t:0,sig:'7'},{t:3200,sig:'7'}], th: {}, final: true, wantStable: true },
  // final=false（预算未到）绝不吃跨度兜底
  { trace: [{t:0,sig:'7'},{t:3200,sig:'7'}], th: {}, final: false, wantStable: false },
  // 中途变过一次再变回，最终相邻段不足 3 且 mismatches 非零 ⇒ 判不稳
  { trace: [{t:0,sig:'7'},{t:1500,sig:'9'},{t:3300,sig:'7'}], th: {}, final: true, wantStable: false },
];
for (const c of cases) {
  const r = m.decideStability(c.trace, Object.assign({}, m.TH, c.th), c.final);
  out.push({ got: r.stable, want: c.wantStable, reason: r.reason });
}
console.log(JSON.stringify(out));
"""
    r = _run_node(js)
    assert r.returncode == 0, r.stderr
    for row in json.loads(r.stdout):
        assert row["got"] == row["want"], row


@pytest.mark.skipif(NODE is None, reason="node 不可用")
def test_wait_stable_slow_ipc_static_vs_mutating_browser():
    try:
        import playwright  # noqa: F401
    except ImportError:
        pytest.skip("Python playwright 未安装")

    # CI pytest-unit 只装 Python playwright 不装 Node npm 包——缺 Node playwright 时显式 skip（项目约定：不静默通过）
    probe_mod = subprocess.run(
        ["node", "-e", "require('module').createRequire(require('path').resolve('scripts/check_chart_values.js'))('playwright')"],
        cwd=str(ROOT), capture_output=True, text=True, timeout=30,
    )
    if probe_mod.returncode != 0 and "Cannot find module" in (probe_mod.stderr + probe_mod.stdout):
        pytest.skip("Node playwright npm 模块未安装（CI pytest-unit 环境）——本地已实跑浏览器验证，纯函数矩阵测试仍全量执行")

    js = r"""
const Module = require('module');
const path = require('path');
const fs = require('fs');
const os = require('os');
const reqFromScript = Module.createRequire(path.resolve('scripts/check_chart_values.js'));
const { chromium } = reqFromScript('playwright');
const m = require('./scripts/check_chart_values.js');

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'w1554_stab_'));
  const staticPath = path.join(dir, 'static.html');
  const mutPath = path.join(dir, 'mut.html');
  fs.writeFileSync(staticPath, '<!doctype html><svg width="300" height="200"><g id="g"></g></svg><script>const g=document.getElementById("g");for(let i=0;i<20;i++){const r=document.createElementNS("http://www.w3.org/2000/svg","rect");g.appendChild(r);}</script>');
  fs.writeFileSync(mutPath, '<!doctype html><svg width="300" height="200"><g id="g"></g></svg><script>const g=document.getElementById("g");setInterval(()=>{const r=document.createElementNS("http://www.w3.org/2000/svg","rect");g.appendChild(r);},120);</script>');

  const browser = await chromium.launch({ headless: true });
  // 缩短预算到 1200ms 便于快测：每次 evaluate 人为拖慢 1250ms ⇒ 样本 1 在 ~1250ms、样本 2 在 ~2700ms，跨度 ~1450ms ≥ 1200ms
  m.TH.maxStableMs = 1200;

  async function runOn(file) {
    const page = await browser.newPage();
    await page.goto('file:///' + file.replace(/\\/g, '/'));
    const origEval = page.evaluate.bind(page);
    page.evaluate = async (fn, arg) => {
      await new Promise((res) => setTimeout(res, 1250));
      return origEval(fn, arg);
    };
    const res = await m.waitStable(page);
    await page.close();
    return res;
  }

  const s = await runOn(staticPath);
  const mu = await runOn(mutPath);
  await browser.close();
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(JSON.stringify({ staticRes: s, mutRes: mu }));
})().catch((e) => { console.error(e && e.stack || String(e)); process.exit(2); });
"""
    r = _run_node(js, timeout=90)
    if r.returncode != 0 and ("Executable doesn't exist" in r.stderr or "browserType.launch" in r.stderr):
        pytest.skip(f"Chromium 未安装（CI pytest-unit 环境）：{r.stderr[-120:]}")
    assert r.returncode == 0, r.stdout + r.stderr
    out = json.loads(r.stdout.strip().splitlines()[-1])

    s = out["staticRes"]
    assert s["stable"] is True, s
    assert s["samples"] == 2 and s["reason"] == "steady-span-starved", s

    mu = out["mutRes"]
    assert mu["stable"] is False and mu["reason"] == "dom-changed", mu
