//! lint_links_rs — ST-05 zero-dependency Rust equivalent of scripts/lint_links.py.
//!
//! Scope: internal link checking (default mode, --dir / --internal / --exclude /
//! --root). Output format, ordering, path display and exit code mirror the Python
//! original byte-for-byte so dual-track comparison can prove semantic equivalence.
//! --external / --all / --fix are explicitly rejected (fail-closed) rather than
//! silently skipped.

use std::collections::HashSet;
use std::env;
use std::fs;
use std::path::{Component, Path, PathBuf};
use std::process::{Command, ExitCode};

const EXTERNAL_SCHEMES: &[&str] = &[
    "http://", "https://", "//", "mailto:", "tel:", "javascript:", "data:", "ftp:", "file:",
];
const DEFAULT_EXCLUDE: &[&str] = &[
    "node_modules", "_template.html", "archive/", "tmpe/", "_w588_ce.html",
];

#[derive(Debug)]
struct Config {
    root: PathBuf,
    scan_dir: PathBuf,
    do_internal: bool,
    do_external: bool,
    exclude: Vec<String>,
}

fn parse_args() -> Result<Config, String> {
    let args: Vec<String> = env::args().skip(1).collect();
    let default_root = Path::new(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .and_then(|p| p.parent())
        .unwrap_or_else(|| Path::new("."))
        .to_path_buf();
    let mut root = default_root;
    let mut raw_dir = "site".to_string();
    let mut internal = false;
    let mut external = false;
    let mut all = false;
    let mut fix = false;
    let mut exclude: Option<Vec<String>> = None;
    let mut i = 0;
    while i < args.len() {
        match args[i].as_str() {
            "--internal" => internal = true,
            "--external" => external = true,
            "--all" => all = true,
            "--fix" => fix = true,
            "--dir" | "--root" => {
                let key = args[i].as_str();
                i += 1;
                if i >= args.len() {
                    return Err(format!("{} 缺少参数", key));
                }
                if key == "--dir" {
                    raw_dir = args[i].clone();
                } else {
                    root = PathBuf::from(&args[i]);
                }
            }
            "--exclude" => {
                let mut vals = Vec::new();
                i += 1;
                while i < args.len() && !args[i].starts_with("--") {
                    vals.push(args[i].clone());
                    i += 1;
                }
                exclude = Some(vals);
                continue;
            }
            other => return Err(format!("未知参数: {}", other)),
        }
        i += 1;
    }
    if fix || external || all {
        return Err("ST-05 试点仅覆盖站内只读校验；--fix / --external / --all 未实现（fail-closed，请保留 Python 正本）".to_string());
    }
    let scan_dir = {
        let p = PathBuf::from(&raw_dir);
        if p.is_absolute() {
            p
        } else {
            root.join(&raw_dir)
        }
    };
    Ok(Config {
        root,
        scan_dir: win_clean(&scan_dir),
        do_internal: if internal || external || all {
            internal || all
        } else {
            true
        },
        do_external: false,
        exclude: exclude.unwrap_or_else(|| DEFAULT_EXCLUDE.iter().map(|s| s.to_string()).collect()),
    })
}

/// Python Path.resolve() on Windows keeps plain drive paths; Rust canonicalize()
/// prepends the verbatim `\\?\` prefix. Strip it so display_path matches Python.
fn win_clean(p: &Path) -> PathBuf {
    let s = p.to_string_lossy();
    if let Some(rest) = s.strip_prefix(r"\\?\") {
        PathBuf::from(rest)
    } else {
        p.to_path_buf()
    }
}

fn norm_key(s: &str) -> String {
    let t = s.trim().trim_matches('"').replace('\\', "/");
    let mut out = String::with_capacity(t.len());
    let mut prev_slash = false;
    for ch in t.chars() {
        if ch == '/' {
            if !prev_slash {
                out.push('/');
            }
            prev_slash = true;
        } else {
            out.push(ch);
            prev_slash = false;
        }
    }
    out
}

fn display_path(path: &Path, root: &Path) -> String {
    if let Ok(rel) = path.strip_prefix(root) {
        // Python Path(".").relative_to(ROOT) -> PurePosixPath("."), str=".",
        // while Rust strip_prefix on ROOT.join(".") yields an empty Path.
        if rel.as_os_str().is_empty() {
            return ".".to_string();
        }
        rel.to_string_lossy().replace('\\', "/")
    } else {
        path.to_string_lossy().to_string()
    }
}

fn is_under_root(path: &Path, root: &Path) -> bool {
    let p = path.to_string_lossy().to_lowercase().replace('\\', "/");
    let r = root.to_string_lossy().to_lowercase().replace('\\', "/");
    let r = r.trim_end_matches('/');
    p == r || p.starts_with(&format!("{}/", r))
}

fn collect_files(base: &Path) -> Vec<PathBuf> {
    if !base.exists() {
        return Vec::new();
    }
    let mut stack = vec![base.to_path_buf()];
    let mut out = Vec::new();
    while let Some(dir) = stack.pop() {
        let entries = match fs::read_dir(&dir) {
            Ok(e) => e,
            Err(_) => continue,
        };
        for entry in entries.flatten() {
            let p = entry.path();
            let meta = match entry.file_type() {
                Ok(m) => m,
                Err(_) => continue,
            };
            if meta.is_dir() {
                stack.push(p);
            } else if meta.is_file() {
                let ext = p.extension().and_then(|e| e.to_str()).unwrap_or("").to_lowercase();
                if ext == "html" || ext == "htm" || ext == "md" {
                    out.push(p);
                }
            }
        }
    }
    // Python PurePath.__lt__ compares case-folded _cparts component-by-component
    // (ntpath.normcase on Windows), not the whole joined string.
    out.sort_by(|a, b| path_cparts(a).cmp(&path_cparts(b)));
    out
}

fn path_cparts(p: &Path) -> Vec<String> {
    p.components()
        .filter(|c| !matches!(c, Component::Prefix(_) | Component::RootDir))
        .map(|c| c.as_os_str().to_string_lossy().to_lowercase())
        .collect()
}

fn filter_gitignored(files: Vec<PathBuf>, root: &Path) -> Vec<PathBuf> {
    if files.is_empty() {
        return files;
    }
    let payload = files
        .iter()
        .map(|p| p.to_string_lossy().to_string())
        .collect::<Vec<_>>()
        .join("\n")
        + "\n";
    let out = Command::new("git")
        .args(["-c", "core.quotePath=false", "check-ignore", "--stdin"])
        .current_dir(root)
        .stdin(std::process::Stdio::piped())
        .stdout(std::process::Stdio::piped())
        .stderr(std::process::Stdio::null())
        .spawn();
    let mut child = match out {
        Ok(c) => c,
        Err(_) => return files,
    };
    use std::io::Write;
    // Python subprocess.run(input=..., capture_output=True) uses communicate()
    // to pump stdin and stdout concurrently. Serial write_all() then
    // wait_with_output() deadlocks when git fills the stdout pipe buffer before
    // consuming all stdin (full-repo --dir .). Pump stdin on a worker thread.
    let writer = child.stdin.take().map(|mut stdin| {
        std::thread::spawn(move || stdin.write_all(payload.as_bytes()))
    });
    let output = match child.wait_with_output() {
        Ok(o) => o,
        Err(_) => return files,
    };
    if let Some(w) = writer {
        if !matches!(w.join(), Ok(Ok(()))) {
            return files;
        }
    }
    let ignored: HashSet<String> = String::from_utf8_lossy(&output.stdout)
        .lines()
        .filter(|ln| !ln.trim().is_empty())
        .map(norm_key)
        .collect();
    if ignored.is_empty() {
        return files;
    }
    let before = files.len();
    let kept: Vec<PathBuf> = files
        .into_iter()
        .filter(|f| !ignored.contains(&norm_key(&f.to_string_lossy())))
        .collect();
    println!("[gitignore] 已排除 {} 个 gitignore 本地件", before - kept.len());
    kept
}

fn is_excluded(f: &Path, root: &Path, exclude: &[String]) -> bool {
    let disp = display_path(f, root);
    exclude.iter().any(|tok| disp.contains(tok))
}

fn is_skip(url: &str) -> bool {
    let u = url.trim();
    u.is_empty() || u.starts_with('#') || u.starts_with('/')
}

fn is_external(url: &str) -> bool {
    let u = url.trim().to_lowercase();
    EXTERNAL_SCHEMES.iter().any(|s| u.starts_with(s))
}

fn percent_decode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' && i + 2 < bytes.len() {
            if let (Some(h), Some(l)) = (hex_val(bytes[i + 1]), hex_val(bytes[i + 2])) {
                out.push(h * 16 + l);
                i += 3;
                continue;
            }
        }
        out.push(bytes[i]);
        i += 1;
    }
    String::from_utf8_lossy(&out).to_string()
}

fn hex_val(b: u8) -> Option<u8> {
    match b {
        b'0'..=b'9' => Some(b - b'0'),
        b'a'..=b'f' => Some(b - b'a' + 10),
        b'A'..=b'F' => Some(b - b'A' + 10),
        _ => None,
    }
}

fn split_local_url(raw: &str) -> (String, String, String) {
    let s = raw.trim();
    let (path_part, fragment) = match s.find('#') {
        Some(idx) => (&s[..idx], format!("#{}", &s[idx + 1..])),
        None => (s, String::new()),
    };
    let (path_part, query) = match path_part.find('?') {
        Some(idx) => (&path_part[..idx], format!("?{}", &path_part[idx + 1..])),
        None => (path_part, String::new()),
    };
    if path_part.is_empty() {
        return (String::new(), String::new(), query + &fragment);
    }
    (path_part.to_string(), percent_decode(path_part), query + &fragment)
}

fn normalize_path(p: &Path) -> PathBuf {
    let mut out = PathBuf::new();
    let mut has_root = false;
    for c in p.components() {
        match c {
            Component::Prefix(_) | Component::RootDir => {
                out.push(c.as_os_str());
                has_root = true;
            }
            Component::CurDir => {}
            Component::ParentDir => {
                if !out.pop() && !has_root {
                    out.push("..");
                }
            }
            Component::Normal(s) => out.push(s),
        }
    }
    if let Ok(c) = p.canonicalize() {
        return win_clean(&c);
    }
    win_clean(&out)
}

fn resolve_target(base_file: &Path, decoded: &str) -> PathBuf {
    let p = Path::new(decoded);
    let joined = if p.is_absolute() {
        p.to_path_buf()
    } else {
        base_file.parent().unwrap_or_else(|| Path::new(".")).join(p)
    };
    normalize_path(&joined)
}

fn fallback_to_repo_root(decoded: &str, root: &Path) -> Option<PathBuf> {
    let parts: Vec<&str> = Path::new(decoded)
        .components()
        .map(|c| c.as_os_str().to_str().unwrap_or(""))
        .collect();
    if !parts.iter().any(|p| *p == "..") {
        return None;
    }
    let rel: PathBuf = parts
        .iter()
        .filter(|p| **p != ".." && !p.is_empty() && **p != "." && !p.contains(':'))
        .collect();
    if rel.components().count() == 0 {
        return None;
    }
    let cand = normalize_path(&root.join(rel));
    if cand.exists() {
        Some(cand)
    } else {
        None
    }
}

fn check_internal(base_file: &Path, raw_url: &str, root: &Path) -> (bool, PathBuf, String) {
    let url = raw_url.trim();
    let (path_part, decoded, _rest) = split_local_url(url);
    if path_part.is_empty() {
        return (base_file.exists(), base_file.to_path_buf(), url.to_string());
    }
    let target = resolve_target(base_file, &decoded);
    let ok = target.exists();
    if !ok && !is_under_root(&target, root) {
        if let Some(alt) = fallback_to_repo_root(&decoded, root) {
            return (true, alt.clone(), format!("~{}", display_path(&alt, root)));
        }
    }
    (ok, target.clone(), display_path(&target, root))
}

// ---------------- HTML tokenizer (href/src with line numbers) ----------------

fn decode_entity(s: &str) -> String {
    if !s.starts_with('&') || !s.ends_with(';') {
        return s.to_string();
    }
    let body = &s[1..s.len() - 1];
    if let Some(num) = body.strip_prefix('#') {
        let cp = if let Some(hex) = num.strip_prefix('x').or_else(|| num.strip_prefix('X')) {
            u32::from_str_radix(hex, 16).ok()
        } else {
            num.parse::<u32>().ok()
        };
        if let Some(cp) = cp.and_then(char::from_u32) {
            return cp.to_string();
        }
        return s.to_string();
    }
    match body {
        "amp" => "&".to_string(),
        "lt" => "<".to_string(),
        "gt" => ">".to_string(),
        "quot" => "\"".to_string(),
        "apos" => "'".to_string(),
        "nbsp" => "\u{00a0}".to_string(),
        _ => s.to_string(),
    }
}

fn decode_html_entities(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let bytes = s.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'&' {
            if let Some(rel_end) = s[i..].find(';') {
                let end = i + rel_end + 1;
                out.push_str(&decode_entity(&s[i..end]));
                i = end;
                continue;
            }
        }
        let ch = s[i..].chars().next().unwrap();
        out.push(ch);
        i += ch.len_utf8();
    }
    out
}

fn is_tag_name_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b':' || b == b'_' || b == b'.' || b == b'-'
}

fn extract_html_links(text: &str) -> Vec<(usize, String)> {
    let bytes = text.as_bytes();
    let len = bytes.len();
    let mut out = Vec::new();
    let mut i = 0;
    let mut line = 1usize;
    while i < len {
        if bytes[i] == b'\n' {
            line += 1;
            i += 1;
            continue;
        }
        if bytes[i] != b'<' {
            i += 1;
            continue;
        }
        let start_line = line;
        // Comments / doctype / processing instructions
        if i + 1 < len && (bytes[i + 1] == b'!' || bytes[i + 1] == b'?') {
            i += 2;
            while i < len {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                if bytes[i] == b'>' {
                    i += 1;
                    break;
                }
                i += 1;
            }
            continue;
        }
        if i + 1 < len && bytes[i + 1] == b'/' {
            i += 2;
            let mut tag = Vec::new();
            while i < len && is_tag_name_char(bytes[i]) {
                tag.push(bytes[i].to_ascii_lowercase());
                i += 1;
            }
            while i < len {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                if bytes[i] == b'>' {
                    i += 1;
                    break;
                }
                i += 1;
            }
            continue;
        }
        if i + 1 >= len || !bytes[i + 1].is_ascii_alphabetic() {
            i += 1;
            continue;
        }
        i += 1;
        let mut tag = Vec::new();
        while i < len && is_tag_name_char(bytes[i]) {
            tag.push(bytes[i].to_ascii_lowercase());
            i += 1;
        }
        let tag_name = String::from_utf8_lossy(&tag).to_string();
        let is_cdata = tag_name == "script" || tag_name == "style";
        // Attributes
        while i < len {
            while i < len && (bytes[i].is_ascii_whitespace() || bytes[i] == b'/') {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                i += 1;
            }
            if i >= len || bytes[i] == b'>' {
                if i < len {
                    i += 1;
                }
                break;
            }
            let mut name = Vec::new();
            while i < len
                && bytes[i] != b'='
                && bytes[i] != b'>'
                && bytes[i] != b'/'
                && !bytes[i].is_ascii_whitespace()
            {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                name.push(bytes[i].to_ascii_lowercase());
                i += 1;
            }
            while i < len && bytes[i].is_ascii_whitespace() {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                i += 1;
            }
            let mut value = String::new();
            if i < len && bytes[i] == b'=' {
                i += 1;
                while i < len && bytes[i].is_ascii_whitespace() {
                    if bytes[i] == b'\n' {
                        line += 1;
                    }
                    i += 1;
                }
                if i < len && (bytes[i] == b'"' || bytes[i] == b'\'') {
                    let quote = bytes[i];
                    i += 1;
                    let mut vbytes = Vec::new();
                    while i < len && bytes[i] != quote {
                        if bytes[i] == b'\n' {
                            line += 1;
                        }
                        vbytes.push(bytes[i]);
                        i += 1;
                    }
                    if i < len {
                        i += 1;
                    }
                    value = String::from_utf8_lossy(&vbytes).to_string();
                } else {
                    let mut vbytes = Vec::new();
                    while i < len
                        && bytes[i] != b'>'
                        && !bytes[i].is_ascii_whitespace()
                    {
                        if bytes[i] == b'\n' {
                            line += 1;
                        }
                        vbytes.push(bytes[i]);
                        i += 1;
                    }
                    value = String::from_utf8_lossy(&vbytes).to_string();
                }
            }
            let name_s = String::from_utf8_lossy(&name).to_string();
            if (name_s == "href" || name_s == "src") && !value.is_empty() {
                out.push((start_line, decode_html_entities(&value)));
            }
        }
        if is_cdata {
            let close = format!("</{}", tag_name);
            while i < len {
                if bytes[i] == b'\n' {
                    line += 1;
                }
                if bytes[i] == b'<' && i + close.len() <= len
                    && bytes[i..i + close.len()].eq_ignore_ascii_case(close.as_bytes())
                {
                    break;
                }
                i += 1;
            }
        }
    }
    out
}

// ---------------- Markdown links ----------------

fn strip_inline_code(line: &str) -> String {
    let mut out = String::with_capacity(line.len());
    let mut i = 0;
    while i < line.len() {
        if line.as_bytes()[i] == b'`' {
            if let Some(rel) = line[i + 1..].find('`') {
                i += 1 + rel + 1;
                continue;
            }
        }
        let ch = line[i..].chars().next().unwrap();
        out.push(ch);
        i += ch.len_utf8();
    }
    out
}

fn strip_md_code(text: &str) -> String {
    let mut out = Vec::new();
    let mut in_fence = false;
    let mut fence_char = b'\0';
    for line in text.lines() {
        let trimmed = line.trim_start();
        let fence = if trimmed.starts_with("```") {
            Some(b'`')
        } else if trimmed.starts_with("~~~") {
            Some(b'~')
        } else {
            None
        };
        if let Some(mark) = fence {
            if !in_fence {
                in_fence = true;
                fence_char = mark;
                out.push(String::new());
                continue;
            } else if mark == fence_char {
                in_fence = false;
                out.push(String::new());
                continue;
            }
        }
        out.push(if in_fence { String::new() } else { strip_inline_code(line) });
    }
    out.join("\n")
}

fn extract_markdown_links(text: &str) -> Vec<(usize, String)> {
    let stripped = strip_md_code(text);
    let mut out = Vec::new();
    for (idx, line) in stripped.lines().enumerate() {
        let b = line.as_bytes();
        let mut i = 0;
        while i < b.len() {
            if b[i] != b'[' {
                i += 1;
                continue;
            }
            let close_bracket = match line[i + 1..].find(']') {
                Some(p) => i + 1 + p,
                None => break,
            };
            if close_bracket + 1 >= b.len() || b[close_bracket + 1] != b'(' {
                i += 1;
                continue;
            }
            let mut j = close_bracket + 2;
            let url_start = j;
            while j < b.len() && b[j] != b')' && !b[j].is_ascii_whitespace() {
                j += 1;
            }
            if j == url_start {
                i += 1;
                continue;
            }
            let url = &line[url_start..j];
            // optional title: \s+"[^"]*"
            let k = j;
            let mut ws = k;
            while ws < b.len() && b[ws].is_ascii_whitespace() {
                ws += 1;
            }
            let mut after = j;
            if ws > k && ws < b.len() && b[ws] == b'"' {
                if let Some(rel) = line[ws + 1..].find('"') {
                    after = ws + 1 + rel + 1;
                }
            }
            if after < b.len() && b[after] == b')' {
                out.push((idx + 1, url.to_string()));
                i = after + 1;
            } else {
                i += 1;
            }
        }
    }
    out
}

fn extract_links(f: &Path, text: &str) -> Vec<(usize, String)> {
    let ext = f.extension().and_then(|e| e.to_str()).unwrap_or("").to_lowercase();
    if ext == "html" || ext == "htm" {
        extract_html_links(text)
    } else {
        extract_markdown_links(text)
    }
}

fn main() -> ExitCode {
    let cfg = match parse_args() {
        Ok(c) => c,
        Err(e) => {
            eprintln!("[ERROR] {}", e);
            return ExitCode::from(2);
        }
    };
    if !cfg.scan_dir.exists() {
        eprintln!("[ERROR] 扫描目录不存在: {}", cfg.scan_dir.display());
        return ExitCode::from(2);
    }
    let mut files = collect_files(&cfg.scan_dir);
    files = filter_gitignored(files, &cfg.root);
    if !cfg.exclude.is_empty() {
        let before = files.len();
        files.retain(|f| !is_excluded(f, &cfg.root, &cfg.exclude));
        if files.len() != before {
            let list = cfg
                .exclude
                .iter()
                .map(|s| format!("'{}'", s))
                .collect::<Vec<_>>()
                .join(", ");
            println!("[exclude] 已排除 {} 个文件: [{}]", before - files.len(), list);
        }
    }
    println!(
        "扫描目录: {}  文件数: {}",
        display_path(&cfg.scan_dir, &cfg.root),
        files.len()
    );
    println!(
        "模式: {} + {}",
        if cfg.do_internal { "internal" } else { "--" },
        if cfg.do_external { "external" } else { "--" }
    );
    println!("{}", "-".repeat(60));

    let mut checked = 0usize;
    let mut broken = 0usize;
    for f in &files {
        let text = match fs::read_to_string(f) {
            Ok(t) => t,
            Err(e) => {
                eprintln!("[ERROR] {} 读取失败: {}", display_path(f, &cfg.root), e);
                continue;
            }
        };
        for (line, raw) in extract_links(f, &text) {
            let url = raw.trim();
            if is_skip(url) {
                continue;
            }
            if is_external(url) {
                continue;
            }
            if cfg.do_internal {
                checked += 1;
                let (ok, target, disp_raw) = check_internal(f, url, &cfg.root);
                let disp = display_path(&target, &cfg.root);
                if ok {
                    println!(
                        "[OK]     {}:{}  {}  ->  {}",
                        display_path(f, &cfg.root),
                        line,
                        url,
                        disp
                    );
                    if disp_raw.starts_with('~') {
                        println!(
                            "[NOTE]   {}:{}  仓库根回落解析命中（原相对路径越出仓库根·撰写时语境错位）",
                            display_path(f, &cfg.root),
                            line
                        );
                    }
                } else {
                    broken += 1;
                    println!(
                        "[BROKEN] {}:{}  {}  ->  {}",
                        display_path(f, &cfg.root),
                        line,
                        url,
                        disp
                    );
                }
            }
        }
    }
    println!("{}", "-".repeat(60));
    println!("校验完成: {} 链接, {} broken", checked, broken);
    ExitCode::from(if broken > 0 { 1 } else { 0 })
}
