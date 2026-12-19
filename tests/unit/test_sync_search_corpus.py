"""W1316 建/W1317 扩/W1512 拆离·站内搜索语料生成器（sync_search_corpus）单元测试。

W1317（容量 #4）：内嵌形态改为 gzip(JSON)+base64 单串（`EMBEDDED_CORPUS_GZ_B64`），
本文件同步覆盖压缩载荷的生成/对拍语义。
W1512（存量 P2-3）：载荷从 `text-search-app.js` 拆至独立生成物 `text-search-corpus.js`；
生成器只拥有 corpus 文件，app 逻辑文件不再被触碰。

覆盖：
  - 生成幂等：apply → check 零差异
  - 载荷往返：解码 == 权威 JSON 投影（num/title/fullTitle/text·键序固定）
  - 替换边界：corpus 头注释 + 载荷行整体重建；app 逻辑文件不被写入
  - 反引号 / ${ 等旧模板字面量危险序列不再构成限制（JSON+base64 管道天然安全）
  - fail-closed：章节数不为 100 → SystemExit（不写盘）
  - 载荷损坏 → check 判差异（并可由 sync 修复）
  - 真实仓树零漂移 + 拆分形态锁（app 无载荷声明且 < 100KB，corpus 可解码）
"""
import base64
import gzip
import json
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_search_corpus


def _mk_root(tmp_path: Path, texts) -> None:
    app_js = (
        "\n"
        "    const EMBEDDED_DATA = {\n"
        "        chapters: [],\n"
        '        characters: ["孙悟空"],\n'
        "        artifacts: []\n"
        "    };\n"
        "    function decodeCorpus() { return Promise.resolve(); }\n"
    )
    old_corpus = (
        "/* ==========================================================\n"
        "   old header\n"
        "   ========================================================== */\n"
        'const EMBEDDED_CORPUS_GZ_B64 = "";\n'
    )
    (tmp_path / "dataset").mkdir()
    (tmp_path / "site" / "static" / "js").mkdir(parents=True)
    (tmp_path / sync_search_corpus.JS_REL).write_text(app_js, encoding="utf-8")
    (tmp_path / sync_search_corpus.CORPUS_REL).write_text(old_corpus, encoding="utf-8")
    chapters = [
        {"num": i + 1, "title": "题%d" % (i + 1),
         "fullTitle": "第%d回 题%d" % (i + 1, i + 1),
         "text": texts[i]}
        for i in range(100)
    ]
    (tmp_path / sync_search_corpus.JSON_REL).write_text(
        json.dumps({"chapters": chapters}, ensure_ascii=False), encoding="utf-8")


def _expected(texts):
    return [{"num": i + 1, "title": "题%d" % (i + 1),
             "fullTitle": "第%d回 题%d" % (i + 1, i + 1), "text": texts[i]}
            for i in range(100)]


def test_sync_applies_and_is_idempotent(tmp_path):
    texts = ["正文%d" % i for i in range(100)]
    _mk_root(tmp_path, texts)
    app_before = (tmp_path / sync_search_corpus.JS_REL).read_text(encoding="utf-8")
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is True, "初始载荷为空（待同步）"
    assert sync_search_corpus.sync(tmp_path)[0] is True
    out = (tmp_path / sync_search_corpus.CORPUS_REL).read_text(encoding="utf-8")
    assert "old header" not in out
    assert "站内搜索语料载荷" in out
    assert sync_search_corpus.decode_payload(out) == _expected(texts), "载荷往返须与权威 JSON 投影一致"
    assert (tmp_path / sync_search_corpus.JS_REL).read_text(encoding="utf-8") == app_before, \
        "W1512：生成器只写 corpus，app 逻辑文件不得被触碰"
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is False, "重建后应幂等（零差异）"


def test_check_mode_does_not_write(tmp_path):
    _mk_root(tmp_path, ["正文%d" % i for i in range(100)])
    corpus_path = tmp_path / sync_search_corpus.CORPUS_REL
    before = corpus_path.read_text(encoding="utf-8")
    sync_search_corpus.sync(tmp_path, check=True)
    assert corpus_path.read_text(encoding="utf-8") == before


def test_dangerous_sequences_are_now_safe(tmp_path):
    """反引号 / ${ / 多行正文在 JSON+base64 管道下全部可安全往返（旧模板字面量限制解除）。"""
    texts = ["正文%d" % i for i in range(100)]
    texts[0] = "含`反引号与${模板}序列\n第二行"
    _mk_root(tmp_path, texts)
    assert sync_search_corpus.sync(tmp_path)[0] is True
    out = (tmp_path / sync_search_corpus.CORPUS_REL).read_text(encoding="utf-8")
    assert sync_search_corpus.decode_payload(out)[0]["text"] == texts[0]


def test_rejects_wrong_chapter_count(tmp_path):
    _mk_root(tmp_path, ["正文%d" % i for i in range(100)])
    p = tmp_path / sync_search_corpus.JSON_REL
    data = json.loads(p.read_text(encoding="utf-8"))
    data["chapters"] = data["chapters"][:99]
    p.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(SystemExit):
        sync_search_corpus.sync(tmp_path)


def test_corrupt_payload_detected_and_repairable(tmp_path):
    texts = ["正文%d" % i for i in range(100)]
    _mk_root(tmp_path, texts)
    sync_search_corpus.sync(tmp_path)
    corpus_path = tmp_path / sync_search_corpus.CORPUS_REL
    broken = corpus_path.read_text(encoding="utf-8").replace(
        'const EMBEDDED_CORPUS_GZ_B64 = "', 'const EMBEDDED_CORPUS_GZ_B64 = "!!!', 1)
    corpus_path.write_text(broken, encoding="utf-8")
    assert sync_search_corpus.decode_payload(broken) == []
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is True, "损坏载荷必须判差异（fail-closed）"
    assert sync_search_corpus.sync(tmp_path)[0] is True
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is False


def test_trailing_garbage_detected_and_removed(tmp_path):
    """W1513（对抗审查 P3-1）：载荷可解码但文件尾追加垃圾行 ⇒ 必须判差异并重建清除。"""
    texts = ["正文%d" % i for i in range(100)]
    _mk_root(tmp_path, texts)
    sync_search_corpus.sync(tmp_path)
    corpus_path = tmp_path / sync_search_corpus.CORPUS_REL
    corpus_path.write_text(corpus_path.read_text(encoding="utf-8") + "// trailing garbage\n", encoding="utf-8")
    assert sync_search_corpus.decode_payload(corpus_path.read_text(encoding="utf-8")) == _expected(texts), \
        "载荷仍可解码（旧判据盲区）"
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is True, "结构多余行必须判差异"
    assert sync_search_corpus.sync(tmp_path)[0] is True
    assert "trailing garbage" not in corpus_path.read_text(encoding="utf-8")
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is False


def test_check_ignores_cross_platform_zlib_byte_difference(tmp_path):
    """跨平台 zlib 字节差异（压缩级别/mtime 不同但解码等价）不得判漂移（W1512 CI 回归锁）。"""
    texts = ["正文%d" % i for i in range(100)]
    _mk_root(tmp_path, texts)
    chapters = [
        {"num": i + 1, "title": "题%d" % (i + 1),
         "fullTitle": "第%d回 题%d" % (i + 1, i + 1), "text": texts[i]}
        for i in range(100)
    ]
    raw = json.dumps(chapters, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    alt_b64 = base64.b64encode(gzip.compress(raw, compresslevel=1, mtime=123)).decode("ascii")
    corpus_path = tmp_path / sync_search_corpus.CORPUS_REL
    corpus_path.write_text(sync_search_corpus.render_corpus(alt_b64), encoding="utf-8")
    assert sync_search_corpus.decode_payload(corpus_path.read_text(encoding="utf-8")) == _expected(texts)
    assert sync_search_corpus.sync(tmp_path, check=True)[0] is False, \
        "解码等价时不得判漂移（check 不比字节·跨平台 zlib 差异必须被吸收）"


def test_real_tree_no_drift():
    changed, summary = sync_search_corpus.sync(sync_search_corpus.ROOT, check=True)
    assert changed is False, "真实仓树内嵌语料与 dataset/text-search.json 漂移（%s）" % summary


def test_real_tree_payload_split_shape():
    """W1512 拆分形态锁：app 逻辑文件无载荷声明且回落 < 100KB；corpus 独立且可解码。"""
    app = (sync_search_corpus.ROOT / sync_search_corpus.JS_REL).read_text(encoding="utf-8")
    corpus = (sync_search_corpus.ROOT / sync_search_corpus.CORPUS_REL).read_text(encoding="utf-8")
    assert "const EMBEDDED_CORPUS_GZ_B64" not in app, "app 逻辑文件不得再内嵌语料载荷声明"
    assert len(app.encode("utf-8")) < 100_000, "app 逻辑文件应回落为小体积（实测 %d B）" % len(app.encode("utf-8"))
    assert "corpus payload unavailable" in app, "缺载荷守卫丢失"
    assert "EMBEDDED_CORPUS_GZ_B64 =" in corpus
    assert len(sync_search_corpus.decode_payload(corpus)) == 100
