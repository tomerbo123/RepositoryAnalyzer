from dataclasses import dataclass
from pathlib import Path

from repo_analyzer.models import FileMetrics, RepoReport
from repo_analyzer.scanner import scan_rep

@dataclass(frozen=True)
class LanguageSpec:
    name : str
    line_comment : str | None = None
    block_start : str | None = None
    block_end: str | None = None

_COMMENT_STYLE = ("//", "/*", "*/")
EXTENSIONS : dict[str, LanguageSpec] = {
    ".py" : LanguageSpec("python", "#"),
    ".java": LanguageSpec("Java", *_COMMENT_STYLE),
    ".c": LanguageSpec("C", *_COMMENT_STYLE),
    ".h": LanguageSpec("C/C++ Header", *_COMMENT_STYLE),
    ".cpp": LanguageSpec("C++", *_COMMENT_STYLE),
    ".cs": LanguageSpec("C#", *_COMMENT_STYLE),
    ".s": LanguageSpec("Assembly", line_comment="#", block_start="/*", block_end="*/"),
    ".asm": LanguageSpec("Assembly", line_comment=";"),
    ".js": LanguageSpec("JavaScript", *_COMMENT_STYLE),
    ".html": LanguageSpec("HTML", block_start="<!--", block_end="-->"),
    ".css": LanguageSpec("CSS", block_start="/*", block_end="*/"),
    ".sql": LanguageSpec("SQL", line_comment="--", block_start="/*", block_end="*/"),
    ".sh": LanguageSpec("Shell", line_comment="#"),
    ".md": LanguageSpec("Markdown"),
    ".json": LanguageSpec("JSON"),
    ".toml": LanguageSpec("TOML", line_comment="#"),
    ".yml": LanguageSpec("YAML", line_comment="#"),
    ".yaml": LanguageSpec("YAML", line_comment="#")
}

UNKNOWN_LANG = LanguageSpec("other")

def detect_lang(path: Path) -> LanguageSpec:
    return EXTENSIONS.get(path.suffix.lower(), UNKNOWN_LANG)

def analyze_file(path: Path) -> FileMetrics:
    spec = detect_lang(path)
    code_lines = 0
    comment_lines = 0
    blank_lines = 0
    in_block_comment = False

    with path.open("r") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                blank_lines += 1
                continue
            if in_block_comment:
                comment_lines += 1
                if spec.block_end and spec.block_end in line:
                    in_block_comment = False
                continue
            if spec.line_comment and line.startswith(spec.line_comment):
                comment_lines += 1
                continue
            if spec.block_start and line.startswith(spec.block_start):
                comment_lines += 1
                if spec.block_end and spec.block_end not in line[len(spec.block_start) : ]:
                    in_block_comment = True
                continue
            code_lines += 1
            if spec.block_start and spec.block_start in line:
                after_start = line.split(spec.block_start, 1)[1]
                if spec.block_end and spec.block_end not in after_start:
                    in_block_comment = True
    return FileMetrics(
        path = path,
        language = spec.name,
        code_lines = code_lines,
        comment_lines = comment_lines,
        blank_lines = blank_lines
    )

def analyze_repository(root : Path) -> RepoReport:
    resolved = root.resolve()
    metrics = tuple(analyze_file(path) for path in scan_rep(resolved))
    return RepoReport(root_path = resolved, files = metrics)