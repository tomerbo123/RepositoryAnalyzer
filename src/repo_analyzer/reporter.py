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
    lang_table.add_column("Code", justify = "right", style = "green", footer = f"{report.total_code_lines:,}")
    lang_table.add_column("Comments", justify = "right", style ="yellow", footer = f"{report.total_comment_lines:,}")
    lang_table.add_column("Blanks", justify = "right", style = "dim", footer = f"{report.total_blank_lines:,}")
    lang_table.add_column("Total", justify = "right", style = "bold", footer = f"{report.total_lines:,}")

    summary : LanguageSummary
    for summary in report.by_language():
        lang_table.add_row(
            summary.language,
            str(summary.file_count),
            f"{summary.code_lines}:,",
            f"{summary.comment_lines}:,",
            f"{summary.blank_lines}:,",
            f"{summary.total_lines}:,"
        )

    console.print(lang_table)