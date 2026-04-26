"""Preset rule templates for common use cases."""

from pathlib import Path
from typing import Optional

from rich.console import Console

console = Console(stderr=True)

PRESETS = {
    "developer": {
        "version": "1.0",
        "rules": [
            {
                "name": "Images & Screenshots",
                "match": {"extensions": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"]},
                "action": {"move": "~/Pictures/{YYYY}/{MM}/"},
            },
            {
                "name": "Archives",
                "match": {"extensions": [".zip", ".tar.gz", ".tgz", ".rar", ".7z", ".bz2"]},
                "action": {"move": "~/Archives/{YYYY}/"},
            },
            {
                "name": "Logs",
                "match": {"extensions": [".log"]},
                "action": {"move": "~/Logs/{YYYY}/{MM}/"},
            },
            {
                "name": "ISOs & Disk Images",
                "match": {"extensions": [".iso", ".dmg", ".img"]},
                "action": {"move": "~/ISOs/"},
            },
            {
                "name": "Executables",
                "match": {"extensions": [".exe", ".msi", ".pkg", ".deb", ".rpm"]},
                "action": {"move": "~/Downloads/Executables/"},
            },
            {
                "name": "Old Downloads",
                "match": {"older_than_days": 30},
                "action": {"move": "~/Downloads/Old/{YYYY}/"},
            },
        ],
    },
    "designer": {
        "version": "1.0",
        "rules": [
            {
                "name": "Images",
                "match": {"extensions": [".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"]},
                "action": {"move": "~/Pictures/References/{YYYY}/{MM}/"},
            },
            {
                "name": "Photoshop & Illustrator",
                "match": {"extensions": [".psd", ".ai", ".xd", ".fig"]},
                "action": {"move": "~/Design/Projects/{YYYY}/"},
            },
            {
                "name": "Fonts",
                "match": {"extensions": [".ttf", ".otf", ".woff", ".woff2"]},
                "action": {"move": "~/Design/Fonts/"},
            },
            {
                "name": "Mockups",
                "match": {"patterns": ["*mockup*", "*Mockup*"]},
                "action": {"move": "~/Design/Mockups/{YYYY}/"},
            },
            {
                "name": "Palettes",
                "match": {"extensions": [".clr", ".ase", ".gpl"]},
                "action": {"move": "~/Design/Palettes/"},
            },
        ],
    },
    "writer": {
        "version": "1.0",
        "rules": [
            {
                "name": "Documents",
                "match": {"extensions": [".pdf", ".docx", ".doc", ".txt", ".rtf"]},
                "action": {"move": "~/Documents/Downloads/{YYYY}/"},
            },
            {
                "name": "Markdown Notes",
                "match": {"extensions": [".md", ".mdx"]},
                "action": {"move": "~/Notes/Imports/{YYYY}/{MM}/"},
            },
            {
                "name": "Ebooks",
                "match": {"extensions": [".epub", ".mobi", ".azw3"]},
                "action": {"move": "~/Books/"},
            },
            {
                "name": "Research Clips",
                "match": {"patterns": ["*clip*", "*note*", "*draft*"]},
                "action": {"move": "~/Notes/Clips/{YYYY}/"},
            },
        ],
    },
    "photos": {
        "version": "1.0",
        "rules": [
            {
                "name": "JPEG Photos",
                "match": {"extensions": [".jpg", ".jpeg"]},
                "action": {"move": "~/Photos/{YYYY}/{MM}/"},
            },
            {
                "name": "PNG Images",
                "match": {"extensions": [".png"]},
                "action": {"move": "~/Pictures/PNG/{YYYY}/{MM}/"},
            },
            {
                "name": "RAW Files",
                "match": {"extensions": [".raw", ".cr2", ".nef", ".arw", ".dng"]},
                "action": {"move": "~/Photos/RAW/{YYYY}/{MM}/"},
            },
            {
                "name": "Screenshots",
                "match": {"regex": "(?i)^(Screen Shot|Screenshot|スクリーンショット).*"},
                "action": {"move": "~/Pictures/Screenshots/{YYYY}/{MM}/"},
            },
            {
                "name": "Old Photos",
                "match": {"older_than_days": 90},
                "action": {"move": "~/Photos/Archive/{YYYY}/"},
            },
        ],
    },
}


def list_presets() -> list:
    return list(PRESETS.keys())


def generate_preset(name: str, output_path: Optional[Path] = None) -> str:
    import yaml

    if name not in PRESETS:
        raise ValueError(f"Unknown preset '{name}'. Available: {', '.join(PRESETS.keys())}")

    content = yaml.safe_dump(PRESETS[name], sort_keys=False, allow_unicode=True)

    if output_path:
        output_path = Path(output_path)
        output_path.write_text(content, encoding="utf-8")
        console.print(f"[green]Preset written to[/green] {output_path}")

    return content
