# LFS 文本纯度判据 fail-closed 修复方案（W1390 立项·随下个内容批落地）

> 日期：2026-12-02 · 状态：**已实施（W1391 工具批·2026-12-02）** · 来源：W1389 收官后 `git -c ... -z` 全仓扫描（同族审计）
> 关联：坑表 E-145 同族（包装层不核退出码 → 静默 fail-open；原稿误引 E-324 已于 2026-12-02 订正，E-324 实为「级联 manifest 自 add」异族）· W1389 三道机器锁先例

## 一、背景与根因

W1389 终修入口索引时实证的 bug 族：**git 全局旗标错位 → rc≠0 → 调用侧不核 rc → 静默 fail-open → 门禁假绿**。收官后对 scripts/ 全仓约 60 处 git 调用点审计：

- `-z` 共 8 处，**参数顺序全部正确**（无 W1389 同形错位）；
- rc 处理审计发现 1 处真同族：`scripts/check_lfs_text_purity.py`。

```python
# 现状（L80-85）：helper 不核 rc
def _git_bytes(root: str, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", root, *args],
        capture_output=True,
        check=False,          # ← rc≠0 被吞
    ).stdout                  # ← 失败时返回空 bytes

# 消费链（L88-92 + L182）：
def index_entries(root):          # raw = _git_bytes(root, "ls-files", "-s", "-z")
    raw = _git_bytes(...)         # git 失败 ⇒ raw = b""
    for rec in raw.split(b"\0"):  # 空切分 ⇒ 返回 []
...
entries = index_entries(base)     # L182：空 entries ⇒ 「0 违例」假 PASS
```

**影响定性**：潜伏形态（仅 git 本体故障时触发，非 W1389 的常开故障）；但触发后是**门禁本体假绿**（LFS 纯度判据静默放过全部违规），属最危险的红——判据自己不知道自己瞎了。

## 二、修法（fail-closed + 机器锁）

1. **`_git_bytes` 核 rc**（~5 行）：`rc != 0` 时 `raise RuntimeError("git %s 失败 rc=%d: %s" % (args[0], rc, stderr[:200]))`——异常向上传播，判据自然判红（fail-closed），正常仓路径零行为变化；
2. **`index_entries` 不吞异常**：不包 try/except（让 RuntimeError 直达判据顶层）；
3. **机器锁两道**（新增 `tests/unit/test_w1390_lfs_failclosed.py`）：
   - 不变量锁：真仓实跑 `index_entries(ROOT)` 非空（追踪面 ≥1 条）——锁「正常仓必产出」；
   - 语义锁：monkeypatch `subprocess.run` 返回 `rc=129, stdout=b""` → 断言 `pytest.raises(RuntimeError)`——锁「git 失败必判红，绝不假绿」。

## 三、验收

- 新单测 2 例过 + `pytest tests -q` 全绿；
- 仓内实跑 `py -3 scripts/check_lfs_text_purity.py`：rc=0、输出与改前一致（行为不变对拍）；
- verify 全量绿（判据注册面无漂移）。

## 四、搭车方式与预估

- **随下个内容批落地**（不单开批）；预估改动 ~15 行 + 1 个测试文件（2 例）；
- 落地时同步：坑表 **E-145**（包装层不核退出码族）预防段补「lfs 站点已清偿」一笔（同族归零声明）；E-324 属「级联 manifest 自 add」异族，**不得**写入本声明。
