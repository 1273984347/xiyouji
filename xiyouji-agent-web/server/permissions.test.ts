// permissions.test.ts — W1510 权限桥单测（node:test·经 tsx 运行）。
//
// 形态与 security.test.ts / audit.test.ts 一致：真实实现 + 真实临时审计文件，无 mock。
// 覆盖：四模式策略矩阵 / 审计留痕与 deniedToolUseIds / 挂起表与原型污染防护 /
//       handlePermissionResponse 三分支（allow / deny / 未知 id 404）/ 超时可注入并清理 /
//       断开 reject 清理定时器 / bypass 直通 / 未知工具按 command 最保守处理。
// 运行：cd xiyouji-agent-web && node --import tsx --test server/permissions.test.ts
import { test, after } from "node:test";
import assert from "node:assert";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import type { Response } from "express";
import {
  createPermissionBroker,
  createPendingPermissionStore,
  handlePermissionResponse,
  type PermissionBrokerDeps,
} from "./permissions.js";
import type { PermissionRequestPayload } from "./sse.js";
import type { PermissionMode } from "./security.js";

const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "xiyouji-perm-test-"));
let seq = 0;

after(() => fs.rmSync(TMP, { recursive: true, force: true }));

/** 每条用例独占审计文件（AGENT_WEB_AUDIT_LOG 动态读取）⇒ 用例间零串扰。 */
async function withAuditLog<T>(fn: (file: string) => Promise<T> | T, name?: string): Promise<T> {
  seq += 1;
  const file = path.join(TMP, name ?? `case-${seq}`, "audit.jsonl");
  const prev = process.env.AGENT_WEB_AUDIT_LOG;
  process.env.AGENT_WEB_AUDIT_LOG = file;
  try {
    return await fn(file);
  } finally {
    if (prev === undefined) delete process.env.AGENT_WEB_AUDIT_LOG;
    else process.env.AGENT_WEB_AUDIT_LOG = prev;
  }
}

function readAuditEntries(file: string): Array<Record<string, unknown>> {
  if (!fs.existsSync(file)) return [];
  return fs
    .readFileSync(file, "utf8")
    .split("\n")
    .filter((l) => l.trim())
    .map((l) => JSON.parse(l) as Record<string, unknown>);
}

interface Harness {
  broker: ReturnType<typeof createPermissionBroker>;
  store: ReturnType<typeof createPendingPermissionStore>;
  emitted: PermissionRequestPayload[];
  denied: Set<string>;
  deps: PermissionBrokerDeps;
}

function makeHarness(mode: PermissionMode, opts: { timeoutMs?: number; sessionId?: string } = {}): Harness {
  const store = createPendingPermissionStore();
  const emitted: PermissionRequestPayload[] = [];
  const denied = new Set<string>();
  const deps: PermissionBrokerDeps = {
    sessionId: opts.sessionId ?? "s1",
    permissionMode: mode,
    store,
    emitPermissionRequest: (payload) => emitted.push(payload),
    deniedToolUseIds: denied,
    permissionTimeoutMs: opts.timeoutMs,
  };
  return { broker: createPermissionBroker(deps), store, emitted, denied, deps };
}

/** 最小 express Response 替身（只实现 sendError 用到的 status/json）。 */
function fakeRes(): { res: Response; result: () => { status: number; body: unknown } } {
  let status = 200;
  let body: unknown = undefined;
  const res = {
    status(code: number) {
      status = code;
      return res;
    },
    json(payload: unknown) {
      body = payload;
      return res;
    },
  } as unknown as Response;
  return { res, result: () => ({ status, body }) };
}

// ==================== ① 四模式策略矩阵 ====================

test("P1 read 类工具：四种模式下均自动放行，不发请求、不落审计、不记拒绝", async () => {
  for (const mode of ["default", "acceptEdits", "plan", "bypassPermissions"] as const) {
    await withAuditLog((file) => {
      const h = makeHarness(mode);
      return (async () => {
        const decision = await h.broker("read_file", { path: "README.md" }, { toolUseID: "tu-read" });
        assert.deepEqual(decision, { behavior: "allow", updatedInput: { path: "README.md" } }, mode);
        assert.equal(h.emitted.length, 0, `${mode}: read 不应触发前端许可`);
        assert.equal(h.denied.size, 0);
        assert.deepEqual(readAuditEntries(file), [], `${mode}: read 不落审计`);
      })();
    });
  }
});

test("P2 plan 模式：写入与命令拒绝并落 deny 审计 + deniedToolUseIds；read 仍放行", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("plan");
    const w = await h.broker("write_file", { path: "docs/a.md", content: "x" }, { toolUseID: "tu-w" });
    assert.equal(w.behavior, "deny");
    assert.match(String(w.message), /plan 模式为只读规划/);
    const c = await h.broker("run_command", { command: "ls" }, { toolUseID: "tu-c" });
    assert.equal(c.behavior, "deny");
    assert.equal(h.emitted.length, 0);
    assert.deepEqual([...h.denied].sort(), ["tu-c", "tu-w"]);

    const entries = readAuditEntries(file);
    assert.equal(entries.length, 2);
    assert.equal(entries[0].phase, "permission");
    assert.equal(entries[0].decision, "deny");
    assert.equal(entries[0].kind, "write");
    assert.equal(entries[1].kind, "command");
    assert.match(String(entries[0].reason), /plan 模式/);
  });
});

test("P3 acceptEdits：写入自动放行并落 allow 审计；命令仍询问前端", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("acceptEdits", { timeoutMs: 25 });
    const w = await h.broker("write_file", { path: "docs/a.md", content: "x" }, { toolUseID: "tu-w" });
    assert.equal(w.behavior, "allow");
    assert.deepEqual(w.updatedInput, { path: "docs/a.md", content: "x" });
    assert.equal(h.emitted.length, 0);
    const audit = readAuditEntries(file);
    assert.equal(audit.length, 1);
    assert.equal(audit[0].decision, "allow");
    assert.equal(audit[0].kind, "write");
    assert.match(String(audit[0].reason), /acceptEdits 写面自动放行/);

    // 命令面不走 acceptEdits 自动放行 ⇒ 进许可请求（用短超时收尾避免挂起）
    const c = await h.broker("run_command", { command: "git status" }, { toolUseID: "tu-c" });
    assert.equal(h.emitted.length, 1, "acceptEdits 下命令应请求前端许可");
    assert.equal(c.behavior, "deny");
    assert.equal(c.message, "权限请求超时");
  });
});

test("P4 bypassPermissions：直接放行并落 allow 审计，不发许可请求", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("bypassPermissions");
    const r = await h.broker("run_command", { command: "ls" }, { toolUseID: "tu-1" });
    assert.equal(r.behavior, "allow");
    assert.equal(h.emitted.length, 0);
    const audit = readAuditEntries(file);
    assert.equal(audit.length, 1);
    assert.equal(audit[0].decision, "allow");
    assert.match(String(audit[0].reason), /bypassPermissions 模式放行/);
  });
});

// ==================== ② 前端许可链路 ====================

test("P5 default：写操作发 permission_request 并挂起；allow 回执用挂起 input 原样回填", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("default");
    const input = { path: "docs/b.md", content: "hello" };
    const pending = h.broker("write_file", input, { toolUseID: "tu-allow" });

    assert.equal(h.emitted.length, 1);
    const req = h.emitted[0];
    assert.equal(req.toolName, "write_file");
    assert.equal(req.toolUseId, "tu-allow");
    assert.equal(req.sessionId, "s1");
    assert.deepEqual(req.input, input);
    assert.equal(typeof req.requestId, "string");
    assert.ok(req.requestId.length > 0);
    assert.equal(Object.keys(h.store.map).length, 1, "应登记到挂起表");

    const { res, result } = fakeRes();
    handlePermissionResponse(h.store, { requestId: req.requestId, behavior: "allow" }, res);
    assert.equal(result().status, 200);
    assert.deepEqual(result().body, { success: true });
    assert.equal(Object.keys(h.store.map).length, 0, "回执后应清除挂起项");

    const decision = await pending;
    assert.equal(decision.behavior, "allow");
    assert.deepEqual(decision.updatedInput, input, "allow 回执应原样回填挂起时 input");
    const audit = readAuditEntries(file);
    assert.equal(audit.length, 1);
    assert.equal(audit[0].decision, "allow");
    assert.match(String(audit[0].reason), /前端许可决策/);
  });
});

test("P6 default：deny 回执采用请求体 message；缺省回落固定文案；记入 deniedToolUseIds", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("default");
    const p1 = h.broker("write_file", { path: "a.md" }, { toolUseID: "tu-deny-1" });
    const req1 = h.emitted[0];
    const r1 = fakeRes();
    handlePermissionResponse(
      h.store,
      { requestId: req1.requestId, behavior: "deny", message: "用户自定义拒绝" },
      r1.res
    );
    const d1 = await p1;
    assert.equal(d1.behavior, "deny");
    assert.equal(d1.message, "用户自定义拒绝");
    assert.ok(h.denied.has("tu-deny-1"));

    const p2 = h.broker("run_command", { command: "rm -rf /" }, { toolUseID: "tu-deny-2" });
    const req2 = h.emitted[1];
    const r2 = fakeRes();
    handlePermissionResponse(h.store, { requestId: req2.requestId, behavior: "deny" }, r2.res);
    const d2 = await p2;
    assert.equal(d2.behavior, "deny");
    assert.equal(d2.message, "用户拒绝了此操作");
    assert.ok(h.denied.has("tu-deny-2"));

    const audit = readAuditEntries(file);
    assert.equal(audit.length, 2);
    assert.equal(audit[0].decision, "deny");
    assert.equal(audit[0].reason, "用户自定义拒绝");
    assert.equal(audit[1].reason, "用户拒绝了此操作");
  });
});

test("P7 handlePermissionResponse：未知 requestId 返 404；__proto__ / constructor 键不污染存储", () => {
  const store = createPendingPermissionStore();
  assert.equal(Object.getPrototypeOf(store.map), null);
  assert.equal(store.safeKey("__proto__"), null);
  assert.equal(store.safeKey("constructor"), null);
  assert.equal(store.safeKey("prototype"), null);
  assert.equal(store.safeKey(123), null);
  assert.equal(store.safeKey("req-ok"), "req-ok");

  const { res, result } = fakeRes();
  handlePermissionResponse(store, { requestId: "不存在的-id", behavior: "allow" }, res);
  assert.equal(result().status, 404);
  assert.deepEqual(result().body, { error: "权限请求不存在或已超时" });

  const r2 = fakeRes();
  handlePermissionResponse(store, { requestId: "__proto__", behavior: "allow" }, r2.res);
  assert.equal(r2.result().status, 404);
  assert.equal(({} as Record<string, unknown>).polluted, undefined);
  assert.equal(Object.keys(store.map).length, 0);
});

test("P8 非 allow 的 behavior 一律按拒绝处理（不依赖严格字面量）", async () => {
  await withAuditLog(async () => {
    const h = makeHarness("default");
    const p = h.broker("write_file", { path: "a.md" }, { toolUseID: "tu-x" });
    const req = h.emitted[0];
    const { res } = fakeRes();
    handlePermissionResponse(h.store, { requestId: req.requestId, behavior: "maybe", message: "" }, res);
    const d = await p;
    assert.equal(d.behavior, "deny");
    assert.equal(d.message, "用户拒绝了此操作");
  });
});

// ==================== ③ 超时 / 断开 / 未知工具 ====================

test("P9 超时：到期 deny「权限请求超时」+ 清挂起表 + 落 deny 审计", async () => {
  await withAuditLog(async (file) => {
    const h = makeHarness("default", { timeoutMs: 25 });
    const d = await h.broker("write_file", { path: "a.md" }, { toolUseID: "tu-timeout" });
    assert.equal(d.behavior, "deny");
    assert.equal(d.message, "权限请求超时");
    assert.equal(Object.keys(h.store.map).length, 0, "超时后应清除挂起项");
    assert.ok(h.denied.has("tu-timeout"));
    const audit = readAuditEntries(file);
    assert.equal(audit.length, 1);
    assert.equal(audit[0].decision, "deny");
    assert.equal(audit[0].reason, "权限请求超时");
  });
});

test("P10 断开 reject：promise 以断开原因拒绝（不等超时）", async () => {
  await withAuditLog(async () => {
    const h = makeHarness("default", { timeoutMs: 5000 });
    const promise = h.broker("write_file", { path: "a.md" }, { toolUseID: "tu-abort" });
    const req = h.emitted[0];
    const pending = h.store.map[req.requestId];
    assert.ok(pending, "应能按 requestId 取到挂起项");
    // 真实断开路径见 security.ts createSseGuard：先从挂起表删除，再 reject 挂起 Promise
    delete h.store.map[req.requestId];
    pending.reject(new Error("客户端断开连接"));
    await assert.rejects(promise, /客户端断开连接/);
    assert.equal(Object.keys(h.store.map).length, 0);
  });
});

test("P11 未知工具名按 command 处理（最保守）：acceptEdits 下仍请求许可", async () => {
  await withAuditLog(async () => {
    const h = makeHarness("acceptEdits", { timeoutMs: 25 });
    const d = await h.broker("some_new_tool", { foo: 1 }, { toolUseID: "tu-new" });
    assert.equal(h.emitted.length, 1, "未知工具不得被 acceptEdits 当成写面直放");
    assert.equal(d.behavior, "deny");
    assert.equal(d.message, "权限请求超时");
  });
});
