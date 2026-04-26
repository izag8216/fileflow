"""CLI entry point using Click."""

from pathlib import Path

import click
from rich.console import Console

from fileflow.history import History
from fileflow.rules import validate_rules_file
from fileflow.sorter import Sorter
from fileflow.templates import generate_preset, list_presets
from fileflow.watcher import WatcherDaemon

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="fileflow")
def cli():
    """Declarative file organizer — sort by rules, not by hand."""
    pass


@cli.command()
@click.argument("target")
@click.option("--rules", "-r", required=True, type=click.Path(exists=True), help="Path to rules YAML file.")
@click.option("--dry-run", "-n", is_flag=True, help="Preview changes without moving files.")
@click.option("--verbose", "-v", is_flag=True, help="Show skipped files.")
def sort(target, rules, dry_run, verbose):
    """Sort files in TARGET directory according to RULES."""
    sorter = Sorter(Path(rules), dry_run=dry_run, verbose=verbose)
    result = sorter.sort_directory(Path(target))
    sorter.print_summary()
    if result["stats"]["errors"] > 0:
        raise click.ClickException(f"Encountered {result['stats']['errors']} error(s).")


@cli.command()
@click.argument("target")
@click.option("--rules", "-r", required=True, type=click.Path(exists=True), help="Path to rules YAML file.")
@click.option("--dry-run", "-n", is_flag=True, help="Preview changes without moving files.")
@click.option("--delay", "-d", default=2.0, help="Seconds to wait after file change before sorting.")
def watch(target, rules, dry_run, delay):
    """Watch TARGET directory and auto-sort new files."""
    console.print(f"[bold green]Watching[/bold green] {target} (delay={delay}s, dry_run={dry_run})")
    console.print("Press Ctrl+C to stop.")
    daemon = WatcherDaemon(Path(target), Path(rules), dry_run=dry_run, delay=delay)
    daemon.start()


@cli.command()
@click.option("--last", "-l", default=1, help="Number of recent operations to undo.")
def undo(last):
    """Revert the last N sorting operations."""
    history = History()
    ops = history.undo_last(count=last)
    if not ops:
        console.print("[yellow]Nothing to undo.[/yellow]")
        return
    console.print(f"[green]Undone {len(ops)} operation(s):[/green]")
    for op in ops:
        console.print(f"  {op.source} -> {op.destination}")


@cli.command()
@click.option("--preset", "-p", required=True, help="Preset name.")
@click.option("--output", "-o", type=click.Path(), help="Output file path.")
def template(preset, output):
    """Generate a starter rules file from a preset."""
    content = generate_preset(preset, output_path=Path(output) if output else None)
    if not output:
        console.print(content)


@cli.command(name="template-list")
def template_list():
    """List available presets."""
    presets = list_presets()
    console.print("[bold]Available presets:[/bold]")
    for p in presets:
        console.print(f"  - {p}")


@cli.command()
@click.option("--limit", "-l", default=20, help="Number of entries to show.")
def history(limit):
    """Show operation history."""
    hist = History()
    ops = hist.get_recent(limit=limit)
    if not ops:
        console.print("[dim]No history entries.[/dim]")
        return
    console.print("[bold]Recent operations:[/bold]")
    for op in ops:
        status = "[green]done[/green]" if not op.undone else "[red]undone[/red]"
        console.print(f"  [{status}] {op.timestamp} | {op.action} | {op.source} -> {op.destination}")


@cli.command()
@click.argument("rules_file")
def validate(rules_file):
    """Validate a rules YAML file."""
    valid = validate_rules_file(Path(rules_file))
    if valid:
        console.print("[green]Rules file is valid.[/green]")
    else:
        raise click.ClickException("Rules file is invalid.")


def main():
    cli()


if __name__ == "__main__":
    main()
