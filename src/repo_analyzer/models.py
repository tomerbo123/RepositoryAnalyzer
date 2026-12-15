# models which store data

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen = True)
class FileMetrics:
    path: Path
    language: str
    code_lines: int
    comment_lines: int
    blank_lines: int

    def __post_init__(self) -> None:
        if not self.language.strip():
            raise ValueError("language must be a string")
        for field in ["code_lines", "comment_lines", "blank_lines"]:
            if getattr(self, field) < 0:
                raise ValueError(f"{field} must be defined")

    @property
    def total_lines(self) -> int:
        return self.code_lines + self.comment_lines + self.blank_lines

    functions: int = 0
    classes: int = 0
    max_complexity: int = 0

@dataclass(frozen = True)
class LanguageSummary:
    language : str
    file_count : int
    code_lines: int
    comment_lines: int
    blank_lines: int
    total_lines : int

@dataclass
class HealthIssue:
    severity: str
    category: str
    message: str


@dataclass
class RepoReport:
    root_path: Path
    files: list[FileMetrics]

    @property
    def total_files(self) -> int:
        return len(self.files)

    @property
    def total_lines(self) -> int:
        return sum(f.total_lines for f in self.files)

    @property
    def total_comment_lines(self) -> int:
        return sum(f.comment_lines for f in self.files)

    @property
    def total_code_lines(self) -> int:
        return sum(f.code_lines for f in self.files)

    @property
    def total_blank_lines(self) -> int:
        return sum(f.blank_lines for f in self.files)

    @property
    def by_language(self) -> list[LanguageSummary]:
        buckets : dict[str, list[FileMetrics]] = {}
        for f in self.files:
            buckets.setdefault(f.language, []).append(f)

        summaries = []
        for lang, group in buckets.items():
            summaries.append(
                LanguageSummary(
                    language = lang,
                    file_count = len(group),
                    code_lines = sum(f.code_lines for f in group),
                    comment_lines = sum(f.comment_lines for f in group),
                    blank_lines = sum(f.blank_lines for f in group),
                    total_lines = sum(f.total_lines for f in group)
                )
            )
        return sorted(summaries, key = lambda s: s.code_lines, reverse = True)

    @property
    def largest_files(self, limit : int = 5) -> list[FileMetrics]:
        if limit <= 0:
            return []
        return sorted(self.files, key = lambda s: s.total_lines, reverse = True)[:5]

    @property
    def health_issues(self) -> list[HealthIssue]:
        pass

    @property
    def git_summary(self) -> dict[str, object]:
        pass
