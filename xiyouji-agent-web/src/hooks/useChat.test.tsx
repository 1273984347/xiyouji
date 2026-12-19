/**
 * useChat.test.tsx — 流式聊天 hook 行为测试（W1510 新建）
 *
 * 与 useChat.streaming.test.ts（源码级不变量锚）互补：本文件用替身传输层（fetch）
 * 驱动真实 useChat 状态机，覆盖：
 *   ① init → text → done 的成功流（id 改写 / 内容 / isStreaming / durationSec）；
 *   ② SSE error 事件与「无终止事件提前断开」的兜底提示均追加为文本块；
 *   ③ permission_request → handlePermissionAllow / Deny 回执链路（含失败保留卡片）；
 *   ④ handleStop 真正 abort 在途请求；
 * 运行：cd xiyouji-agent-web && npx vitest run src/hooks/useChat.test.tsx
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import { useState } from 'react';
import { useChat } from './useChat';
import { api } from '../utils/api';
import type { Session } from '../types';

vi.mock('tdesign-react', () => ({ MessagePlugin: { error: vi.fn() } }));

import { MessagePlugin } from 'tdesign-react';

function sseResponse(events: unknown[]): Response {
  const chunks = events.map((e) => new TextEncoder().encode(`data: ${JSON.stringify(e)}\n\n`));
  let idx = 0;
  return {
    ok: true,
    status: 200,
    body: {
      getReader: () => ({
        read: async () =>
          idx < chunks.length ? { done: false, value: chunks[idx++] } : { done: true, value: undefined },
      }),
    },
  } as unknown as Response;
}

function makeSession(): Session {
  return { id: 'sess-1', title: '测试会话', model: 'm-test', createdAt: new Date(), messages: [] };
}

function useHarness(initial?: Session) {
  const [sessions, setSessions] = useState<Session[]>(initial ? [initial] : []);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(initial?.id ?? null);
  const [selectedModel] = useState('m-test');
  const hook = useChat({
    currentSession: sessions.find((s) => s.id === currentSessionId),
    currentSessionId,
    selectedModel,
    getAgent: () => undefined,
    addSession: () => {},
    updateSession: () => {},
    updateSessionMessages: () => {},
    updateSessionModel: () => {},
    setCurrentSessionId,
    setSessions,
  });
  return { hook, sessions };
}

describe('useChat · 流式状态机行为（W1510）', () => {
  let fetchMock: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
    localStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('① 成功流：init 改写消息 id，text 累积内容，done 复位 isStreaming 并记录 durationSec', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        { type: 'text', content: '你好' },
        { type: 'text', content: '，取经人' },
        { type: 'done', duration: 1500 },
      ])
    );

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('贫僧自东土来');
    });

    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe('/api/chat');
    const body = JSON.parse(String((init as RequestInit).body));
    expect(body).toMatchObject({ sessionId: 'sess-1', message: '贫僧自东土来', model: 'm-test' });

    const msgs = result.current.sessions[0].messages;
    expect(msgs).toHaveLength(2);
    expect(msgs[0].role).toBe('user');
    expect(msgs[1].id).toBe('a-real');
    expect(msgs[1].content).toBe('你好，取经人');
    expect(msgs[1].isStreaming).toBe(false);
    expect(msgs[1].durationSec).toBe(1.5);
    expect(result.current.hook.isLoading).toBe(false);
  });

  it('② SSE error 事件：错误文案追加为文本块并复位 isStreaming', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        { type: 'error', message: '引擎出错' },
      ])
    );

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('hi');
    });

    const assistant = result.current.sessions[0].messages[1];
    expect(assistant.isStreaming).toBe(false);
    expect(assistant.contentBlocks).toEqual([{ type: 'text', text: '⚠️ 引擎出错' }]);
    expect(result.current.hook.isLoading).toBe(false);
  });

  it('③ 无终止事件提前断开：finally 追加「回答不完整」提示并复位流式态', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        { type: 'text', content: '半截回答' },
      ])
    );

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('hi');
    });

    const assistant = result.current.sessions[0].messages[1];
    expect(assistant.isStreaming).toBe(false);
    const blocks = assistant.contentBlocks ?? [];
    const texts = blocks.filter((b) => b.type === 'text').map((b) => (b as { text: string }).text);
    expect(texts).toContain('半截回答');
    expect(texts.some((t) => t.includes('回答不完整'))).toBe(true);
  });

  it('④ permission_request：弹出权限请求；allow 回执成功后清除卡片', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        {
          type: 'permission_request',
          requestId: 'req-1',
          toolUseId: 'tu-1',
          toolName: 'run_command',
          input: { command: 'git status' },
          sessionId: 'sess-1',
          timestamp: 123,
        },
        { type: 'done', duration: 10 },
      ])
    );
    const spy = vi
      .spyOn(api, 'permissionResponse')
      .mockResolvedValue({ success: true } as Awaited<ReturnType<typeof api.permissionResponse>>);

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('hi');
    });

    expect(result.current.hook.permissionRequest).toMatchObject({
      requestId: 'req-1',
      toolName: 'run_command',
      input: { command: 'git status' },
    });

    await act(async () => {
      await result.current.hook.handlePermissionAllow();
    });
    expect(spy).toHaveBeenCalledWith({ requestId: 'req-1', behavior: 'allow' });
    expect(result.current.hook.permissionRequest).toBeNull();
    spy.mockRestore();
  });

  it('⑤ 权限回执失败：保留卡片并 toast（不假装已生效）', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        {
          type: 'permission_request',
          requestId: 'req-2',
          toolUseId: 'tu-2',
          toolName: 'write_file',
          input: { path: 'a.md' },
          sessionId: 'sess-1',
          timestamp: 456,
        },
        { type: 'done', duration: 10 },
      ])
    );
    const spy = vi.spyOn(api, 'permissionResponse').mockRejectedValue(new Error('网络不可达'));
    const errorSpy = MessagePlugin.error as unknown as ReturnType<typeof vi.fn>;

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('hi');
    });
    await act(async () => {
      await result.current.hook.handlePermissionAllow();
    });

    expect(result.current.hook.permissionRequest).not.toBeNull();
    expect(errorSpy).toHaveBeenCalled();
    spy.mockRestore();
    errorSpy.mockClear();
  });

  it('⑥ handlePermissionDeny：以 deny + 固定文案回执并清除卡片', async () => {
    fetchMock.mockResolvedValue(
      sseResponse([
        { type: 'init', sessionId: 'sess-1', assistantMessageId: 'a-real', model: 'm-test' },
        {
          type: 'permission_request',
          requestId: 'req-3',
          toolUseId: 'tu-3',
          toolName: 'run_command',
          input: { command: 'rm' },
          sessionId: 'sess-1',
          timestamp: 789,
        },
        { type: 'done', duration: 10 },
      ])
    );
    const spy = vi
      .spyOn(api, 'permissionResponse')
      .mockResolvedValue({ success: true } as Awaited<ReturnType<typeof api.permissionResponse>>);

    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      await result.current.hook.sendMessage('hi');
    });
    await act(async () => {
      await result.current.hook.handlePermissionDeny();
    });

    expect(spy).toHaveBeenCalledWith({
      requestId: 'req-3',
      behavior: 'deny',
      message: '用户拒绝了此操作',
    });
    expect(result.current.hook.permissionRequest).toBeNull();
    spy.mockRestore();
  });

  it('⑦ handleStop：真正 abort 在途请求并复位加载态', async () => {
    let seenSignal: AbortSignal | undefined;
    fetchMock.mockImplementation((_url: string, init?: RequestInit) => {
      seenSignal = init?.signal as AbortSignal | undefined;
      return new Promise<Response>((_resolve, reject) => {
        init?.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')));
      });
    });

    const consoleSpy = vi.spyOn(console, 'error').mockImplementation(() => {});
    const { result } = renderHook(() => useHarness(makeSession()));
    await act(async () => {
      const pending = result.current.hook.sendMessage('hi');
      result.current.hook.handleStop();
      await pending;
    });
    consoleSpy.mockRestore();

    expect(seenSignal?.aborted).toBe(true);
    expect(result.current.hook.isLoading).toBe(false);
    const assistant = result.current.sessions[0].messages[1];
    expect(assistant.isStreaming).toBe(false);
  });
});
