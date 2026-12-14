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

    def total_lines(self) -> int:
        return self.code_lines + self.comment_lines + self.blank_lines

    functions: int = 0
    classes: int = 0
    max_complexity: int = 0


@dataclass
class HealthIssue:
    severity: str
    category: str
    message: str


@dataclass
class RepoReport:
    __root_path: Path
    __files: list[FileMetrics]

    @property
    def total_files(self) -> int:
        return len(self.__files)

    @property
    def total_lines(self) -> int:
        return sum(f.total_lines for f in self.__files)

    @property
    def total_code_lines(self) -> int:
        return sum(f.code_lines for f in self.__files)

    @property
    def language_breakdown(self) -> dict[str, dict[str, int]]:
        pass

    @property
    def largest_files(self) -> list[FileMetrics]:
        pass

    @property
    def health_issues(self) -> list[HealthIssue]:
        pass

    @property
    def git_summary(self) -> dict[str, object]:
        pass
