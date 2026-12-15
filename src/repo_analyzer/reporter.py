import json
from rich.console import Console
from rich.table import Table

from repo_analyzer.models import RepoReport, LanguageSummary

def print_terminal_report(report : RepoReport, top_n : int = 5) -> None:
    console = Console()
    console.print(f"\n[bold cyan]Repository:[/bold cyan] {report.root_path}")

    lang_table = Table(title = "Language Breakdown", show_footer = True)
    lang_table.add_column("Language", style = "bold", footer = "Total")
    lang_table.add_column("Files", justify = "right", footer = str(report.total_files))
    lang_table.add_column("Code", justify = "right", style = "green", footer = f"{report.total_code_lines:}")
    lang_table.add_column("Comments", justify = "right", style ="yellow", footer = f"{report.total_comment_lines:}")
    lang_table.add_column("Blanks", justify = "right", style = "dim", footer = f"{report.total_blank_lines:}")
    lang_table.add_column("Total", justify = "right", style = "bold", footer = f"{report.total_lines:}")
    
    for summary in report.by_language:
        lang_table.add_row(
            summary.language,
            str(summary.file_count),
            f"{summary.code_lines:,}",
            f"{summary.comment_lines:,}",
            f"{summary.blank_lines:,}:",
            f"{summary.total_lines:,}:"
        )

    console.print(lang_table)

    if top_n > 0 and report.files:
        console.print()
        files_table = Table(title=f"Top {min(top_n, report.total_files)} Largest Files")
        files_table.add_column("File", style="cyan")
        files_table.add_column("Language")
        files_table.add_column("Code", justify="right", style="green")
        files_table.add_column("Total", justify="right", style="bold")

        for f in report.largest_files(limit=top_n):
            rel_path = f.path.relative_to(report.root_path)
            files_table.add_row(
                str(rel_path),
                f.language,
                f"{f.code_lines:,}",
                f"{f.total_lines:,}",
            )

        console.print(files_table)

def format_json_report(report: RepoReport, top_n: int = 5) -> str:
    payload = {
        "root_path": str(report.root_path),
        "totals": {
            "files": report.total_files,
            "code_lines": report.total_code_lines,
            "comment_lines": report.total_comment_lines,
            "blank_lines": report.total_blank_lines,
            "total_lines": report.total_lines,
        },
        "languages": [
            {
                "language": lang,
                "files": len(files),
                "code_lines": sum(f.code_lines for f in files),
                "comment_lines": sum(f.comment_lines for f in files),
                "blank_lines": sum(f.blank_lines for f in files),
                "total_lines": sum(f.total_lines for f in files),
            }
            for lang, files in report.by_language().items()
        ],
        "largest_files": [
            {
                "path": str(f.path.relative_to(report.root_path)),
                "language": f.language,
                "code_lines": f.code_lines,
                "total_lines": f.total_lines,
            }
            for f in report.largest_files(limit = top_n)
        ],
    }
    return json.dumps(payload, indent = 2)