"""YAML rule parser and validator."""

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from rich.console import Console

console = Console(stderr=True)

REQUIRED_RULE_KEYS = {"name", "match", "action"}
ALLOWED_MATCH_KEYS = {
    "extensions",
    "patterns",
    "regex",
    "older_than_days",
    "mime_prefix",
}
ALLOWED_ACTION_KEYS = {"move", "rename", "delete", "copy"}


def load_rules(path: Path) -> List[Dict[str, Any]]:
    """Load and validate a rules YAML file."""
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError("Rules file must be a YAML mapping at the top level.")

    rules = data.get("rules", [])
    if not isinstance(rules, list):
        raise ValueError("'rules' must be a list.")

    validated = []
    for idx, rule in enumerate(rules):
        if not isinstance(rule, dict):
            raise ValueError(f"Rule {idx + 1} is not a mapping.")

        missing = REQUIRED_RULE_KEYS - set(rule.keys())
        if missing:
            raise ValueError(f"Rule {idx + 1} missing required keys: {missing}")

        match = rule.get("match", {})
        if not isinstance(match, dict):
            raise ValueError(f"Rule {idx + 1}: 'match' must be a mapping.")

        unknown_match = set(match.keys()) - ALLOWED_MATCH_KEYS
        if unknown_match:
            console.print(
                f"[yellow]Warning[/yellow]: Rule {idx + 1} has unknown match keys: {unknown_match}"
            )

        action = rule.get("action", {})
        if not isinstance(action, dict):
            raise ValueError(f"Rule {idx + 1}: 'action' must be a mapping.")

        unknown_action = set(action.keys()) - ALLOWED_ACTION_KEYS
        if unknown_action:
            console.print(
                f"[yellow]Warning[/yellow]: Rule {idx + 1} has unknown action keys: {unknown_action}"
            )

        validated.append(rule)

    return validated


def validate_rules_file(path: Path) -> bool:
    """Validate a rules file without executing. Returns True if valid."""
    try:
        load_rules(path)
        return True
    except Exception as exc:
        console.print(f"[red]Validation failed:[/red] {exc}")
        return False


def find_matching_rule(file_path: Path, rules: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return the first rule that matches the given file path."""
    from fileflow.utils import (
        matches_extension,
        matches_older_than,
        matches_pattern,
        matches_regex,
    )

    for rule in rules:
        match = rule.get("match", {})
        matched = False

        if "extensions" in match:
            if matches_extension(file_path, match["extensions"]):
                matched = True
            else:
                continue

        if "patterns" in match:
            if matches_pattern(file_path, match["patterns"]):
                matched = True
            else:
                continue

        if "regex" in match:
            if matches_regex(file_path, match["regex"]):
                matched = True
            else:
                continue

        if "older_than_days" in match:
            if matches_older_than(file_path, match["older_than_days"]):
                matched = True
            else:
                continue

        if "mime_prefix" in match:
            # Optional: requires python-magic; skip if unavailable
            try:
                import magic

                mime = magic.from_file(str(file_path), mime=True)
                if mime and mime.startswith(match["mime_prefix"]):
                    matched = True
                else:
                    continue
            except Exception:
                continue

        if matched:
            return rule

    return None
