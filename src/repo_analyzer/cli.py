from pathlib import Path
import click

from repo_analyzer.analyzer import analyze_repository
from repo_analyzer.reporter import format_json_report, print_terminal_report


@click.command()
@click.argument(
    "path",
    default=".",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
)
@click.option(
    "--top",
    default = 5,
    show_default = True,
    type = click.IntRange(min = 0),
    help = "Number of largest files to display (0 to hide).",
)
@click.option(
    "--format",
    "output_format",
    default = "table",
    show_default= True,
    type = click.Choice(["table", "json"], case_sensitive =False),
    help = "Output format.",
)
def main(path: Path, top: int, output_format: str) -> None:
    report = analyze_repository(path)

    if output_format == "json":
        click.echo(format_json_report(report, top_n=top))
    else:
        print_terminal_report(report, top_n=top)