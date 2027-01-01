"""W1595：收官链脏件取数面「整目录未跟踪」折叠缺陷根修（DAG sync #12 必红·首犯）.

病根：`git status --porcelain` 缺省把**整目录未跟踪**折叠成一条 `?? dir/`。DAG 逐步快照在首节点
落 result.json 时命中全新目录 `_results/<批>/` ⇒ 链内产物集混入目录项 ⇒ #12 断言用
`git ls-files` 回的是文件路径 ⇒ 目录项永失配 ⇒ sync 必红。W1595 首跑实证；W1593/W1594 未触发
=影子采样件在链前已建目录（目录内有已索引文件时 git 不折叠）。
修法：batch_closeout._status_paths 与 chain_sync.dirty_paths 两处取数面加 `--untracked-files=all`
⇒ 快照 / 越界判定 / 补暂存三面同为文件级口径。
"""
import pathlib
import subprocess
import sys

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import batch_closeout as bc  # noqa: E402
from batch_closeout import (  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）
    _status_paths,
    assert_artifacts_staged,
)
from chain_sync import dirty_paths  # noqa: E402  # E3 覆盖判据：from-import 形态（第 42 门禁）


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 0, (r.stderr or r.stdout)[-300:]
    return r.stdout


def _repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    (repo / "tracked.txt").write_text("x\n", encoding="utf-8")
    _git(repo, "add", "tracked.txt")
    _git(repo, "commit", "-q", "-m", "init")
    return repo


def test_status_paths_expands_untracked_dir_to_files(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    d = repo / "scripts" / "output" / "_results" / "W9999"
    d.mkdir(parents=True)
    (d / "a.json").write_text("{}", encoding="utf-8")
    (d / "b.json").write_text("{}", encoding="utf-8")
    collapsed = _git(repo, "status", "--porcelain")
    # 危害面在场：缺省形态把未跟踪目录折叠成目录项（全新仓折叠到最高未跟踪层 `scripts/`；
    # 真实链内场景 scripts/ 与 output/ 已有索引文件 ⇒ 只折叠 `_results/W9999/`）
    assert any(ln.startswith("?? ") and ln.rstrip().endswith("/") for ln in collapsed.splitlines()), \
        "危害面在场：缺省形态确把未跟踪目录折叠成目录项"
    assert "W9999/a.json" not in collapsed
    monkeypatch.setattr(bc, "ROOT", str(repo))
    paths = _status_paths()
    assert paths == {"scripts/output/_results/W9999/a.json", "scripts/output/_results/W9999/b.json"}
    assert not any(p.endswith("/") for p in paths), "链内产物集不得混入目录项"


def test_assert_artifacts_staged_fresh_dir_end_to_end(tmp_path, monkeypatch):
    """#12 端到端：全新目录产物 add 后断言必须过（修前快照含目录项 ⇒ ls-files 回文件 ⇒ 永失配）。"""
    repo = _repo(tmp_path)
    d = repo / "scripts" / "output" / "_results" / "W9999"
    d.mkdir(parents=True)
    (d / "selfref.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(bc, "ROOT", str(repo))
    arts = _status_paths()          # 修后 = 文件级（修前 = {"scripts/output/_results/W9999/"}）
    assert arts == {"scripts/output/_results/W9999/selfref.json"}
    _git(repo, "add", "--", *sorted(arts))
    assert assert_artifacts_staged(arts) is True
    # 反向锁：真漏 add 时断言仍红（不因修根而放宽）
    (d / "gate.json").write_text("{}", encoding="utf-8")
    assert assert_artifacts_staged(arts | {"scripts/output/_results/W9999/gate.json"}) is False


def test_chain_sync_dirty_paths_expands_untracked_dir(tmp_path):
    repo = _repo(tmp_path)
    d = repo / "newdir"
    d.mkdir()
    (d / "x.txt").write_text("x", encoding="utf-8")
    (repo / "top.txt").write_text("t", encoding="utf-8")
    dirty = dirty_paths(root=str(repo))
    assert {"newdir/x.txt", "top.txt"} <= set(dirty)
    assert not any(p.endswith("/") for p in dirty), "越界/补暂存取数面同为文件级口径"
