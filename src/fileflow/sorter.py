"""Core sorting engine."""

from pathlib import Path
from typing import Any, Dict, List, Optional

from rich.console import Console
from rich.table import Table
from rich.tree import Tree

from fileflow.history import History
from fileflow.rules import find_matching_rule, load_rules
from fileflow.utils import format_path_pattern, resolve_path, safe_move

console = Console(stderr=True)


class Sorter:
    def __init__(self, rules_path: Path, dry_run: bool = False, verbose: bool = False, history: History = None):
        self.rules = load_rules(rules_path)
        self.dry_run = dry_run
        self.verbose = verbose
        self.history = history or History()
        self.stats = {"scanned": 0, "moved": 0, "skipped": 0, "errors": 0}

    def sort_directory(self, target_dir: Path) -> Dict[str, Any]:
        """Sort all files in a directory according to loaded rules."""
        target_dir = resolve_path(target_dir)
        if not target_dir.is_dir():
            raise ValueError(f"Not a directory: {target_dir}")

        files = [f for f in target_dir.iterdir() if f.is_file()]
        operations = []

        for file_path in files:
            self.stats["scanned"] += 1
            result = self._process_file(file_path)
            if result:
                operations.append(result)

        return {
            "operations": operations,
            "stats": self.stats,
        }

    def _process_file(self, file_path: Path) -> Optional[Dict[str, str]]:
        rule = find_matching_rule(file_path, self.rules)
        if rule is None:
            self.stats["skipped"] += 1
            if self.verbose:
                console.print(f"[dim]Skipped[/dim] {file_path.name} (no match)")
            return None

        action = rule.get("action", {})
        rule_name = rule.get("name", "Unnamed")

        try:
            if "move" in action:
                dest_dir = format_path_pattern(action["move"], file_path)
                dest_name = file_path.name
                if "rename" in action:
                    dest_name = format_path_pattern(action["rename"], file_path).name
                dest_path = dest_dir / dest_name

                if self.dry_run:
                    console.print(
                        f"[cyan][DRY-RUN][/cyan] Would move {file_path.name} -> {dest_path}"
                    )
                    return {
                        "source": str(file_path),
                        "destination": str(dest_path),
                        "rule": rule_name,
                        "action": "move",
                    }

                actual_dest = safe_move(file_path, dest_path)
                self.history.record(file_path, actual_dest, "move")
                self.stats["moved"] += 1
                console.print(f"[green]Moved[/green] {file_path.name} -> {actual_dest}")
                return {
                    "source": str(file_path),
                    "destination": str(actual_dest),
                    "rule": rule_name,
                    "action": "move",
                }

            elif "copy" in action:
                import shutil

                dest_dir = format_path_pattern(action["copy"], file_path)
                dest_path = dest_dir / file_path.name
                if self.dry_run:
                    console.print(
                        f"[cyan][DRY-RUN][/cyan] Would copy {file_path.name} -> {dest_path}"
                    )
                    return {
                        "source": str(file_path),
                        "destination": str(dest_path),
                        "rule": rule_name,
                        "action": "copy",
                    }
                dest_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(file_path), str(dest_path))
                self.history.record(file_path, dest_path, "copy")
                self.stats["moved"] += 1
                console.print(f"[blue]Copied[/blue] {file_path.name} -> {dest_path}")
                return {
                    "source": str(file_path),
                    "destination": str(dest_path),
                    "rule": rule_name,
                    "action": "copy",
                }

            elif "delete" in action:
                if self.dry_run:
                    console.print(f"[cyan][DRY-RUN][/cyan] Would delete {file_path.name}")
                    return {
                        "source": str(file_path),
                        "destination": "",
                        "rule": rule_name,
                        "action": "delete",
                    }
                file_path.unlink()
                self.history.record(file_path, Path(""), "delete")
                self.stats["moved"] += 1
                console.print(f"[red]Deleted[/red] {file_path.name}")
                return {
                    "source": str(file_path),
                    "destination": "",
                    "rule": rule_name,
                    "action": "delete",
                }

        except Exception as exc:
            self.stats["errors"] += 1
            console.print(f"[red]Error[/red] processing {file_path.name}: {exc}")
            return None

        self.stats["skipped"] += 1
        return None

    def print_summary(self):
        table = Table(title="Sort Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="magenta")
        table.add_row("Scanned", str(self.stats["scanned"]))
        table.add_row("Moved / Copied / Deleted", str(self.stats["moved"]))
        table.add_row("Skipped", str(self.stats["skipped"]))
        table.add_row("Errors", str(self.stats["errors"]))
        console.print(table)
