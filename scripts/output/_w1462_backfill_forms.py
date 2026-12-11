"""W1462 形态回填：把 W1460/W1461 查明的锚点与降级标注写进坑表条目。

依据：W1458 方案 §3.4 的格式要求——`⇒ **形态**：<一句话>（带实测批次）`，写在条目正文末尾。
"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = "docs/agent/pitfalls-topics"

# (文件, 行号, 内容关键词, 追加的形态字段)
TARGETS = [
    ("css-visual", 12, "提交期与推送期的门禁必须分层",
     "⇒ **形态**：提交期 `.githooks/pre-commit` 跑 `verify_delivery.py --scope auto`（按变更路径子集）；"
     "真全量（guardrails→verify→pytest→ci_sim）只在 `scripts/pre_push_gate.py`（W1460 查明锚点）。"),
    ("flow-collab", 39, "改/加 Markdown 会连锁触发搜索索引与 CSP",
     "⇒ **形态**：声称的「第 20 槽」是**旧编号**（84 槽时代）；现行对应 **第 46 槽「搜索索引新鲜度」**"
     "（verify 有 `section=\"搜索索引\"`）+ 第 56/67 槽 CSP 面（W1460 按语义查证·编号重排非幽灵）。"),
    ("flow-collab", 142, "BOM 二分法",
     "⇒ **形态**：声称的「第 9 槽」是旧编号；现行守卫为 `scripts/check_powershell_parse.py` + "
     "`scripts/check_corruption.py`（W1460 按语义查证·编号重排非幽灵）。"),
    ("flow-collab", 188, "内嵌数据令牌化时必须同步 dataset JSON 副本",
     "⇒ **形态**：声称的「第 25 槽」是旧编号；现行守卫为 `scripts/check_data_copy_chain.py --gate`"
     "（ci_sim 第 5 项「副本链对账(W920建)」·W1460 按语义查证）。"),
    ("flow-collab", 283, "required check 名是分支保护的匹配键",
     "⇒ **形态**：**不可机检**——需 `gh api repos/<o>/<r>/branches/main/protection` 读远端分支保护，"
     "token 无 admin 权限时 403 ⇒ 本地与 CI 均无法确定性判定；保留为协作纪律（W1460 降级）。"),
    ("flow-collab", 300, "新判据接入 CI 优先",
     "⇒ **形态**：由 AGENTS 铁律 8 的**禁改清单**承载（`verify_delivery.py` 属禁改面）——"
     "新口径优先改门禁脚本自身而非挂槽清单（W1460 查明锚点）。"),
    ("flow-collab", 313, "CI 观测面两条纪律",
     "⇒ **形态**：**不可机检**——依赖 `gh run list` 索引延迟与 job step 时长等**时序数据**，"
     "本地与单测环境都没有；保留为协作纪律（W1460 降级）。"),
    ("git-concurrency", 23, "W537 三新规",
     "⇒ **形态**：②版本行整行替换 → `scripts/bump_version.py`；③新建文件须 `git add` → 第 31 槽 C4-f；"
     "①「验证栏以实跑输出为准」→ W1461 新增 `test_changelog_verification_has_evidence`；"
     "④「JS 脚本冒烟」→ W1461 给 `pre_push_gate` 加 `jscheck` 步（W1460/W1461 查明全部锚点）。"),
]


def main():
    changed = 0
    for fname, ln, key, form in TARGETS:
        path = "%s/%s.md" % (ROOT, fname)
        lines = open(path, encoding="utf-8").read().splitlines(keepends=True)
        idx = ln - 1
        line = lines[idx]
        if key not in line:
            print("MISMATCH %s:%d 期望含 %r" % (fname, ln, key))
            continue
        if "⇒ **形态**" in line:
            print("SKIP     %s:%d 已有形态字段" % (fname, ln))
            continue
        body = line.rstrip("\n")
        lines[idx] = body + " " + form + "\n"
        open(path, "w", encoding="utf-8", newline="\n").write("".join(lines))
        print("OK       %s:%d %s" % (fname, ln, key[:24]))
        changed += 1
    print("---- 回填 %d 处 ----" % changed)


if __name__ == "__main__":
    main()
