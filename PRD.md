# fileflow PRD

## 1. Overview

fileflow is a lightweight, declarative CLI tool for rule-based file organization. Users define sorting rules in YAML (by extension, date patterns, filename regex, or MIME type), and fileflow sorts files automatically. It supports dry-run, undo, and preset templates for quick starts.

**Project Type:** CLI Tool  
**Language:** Python 3.9+  
**License:** MIT  
**Target Repo:** `izag8216/fileflow`

---

## 2. Problem & Solution

**Problem:** Downloads and Desktop folders accumulate files endlessly. Manual cleanup is tedious. Existing tools (Hazel, organize) are either paid or have steep learning curves.

**Solution:** A zero-config, YAML-declarative file sorter with:
- Dry-run preview before any move
- Undo history (SQLite-backed)
- Watchdog-based auto-sort daemon
- Built-in presets (developer, designer, writer, photos)

---

## 3. Core Features

| Feature | Description |
|---------|-------------|
| `sort` | One-shot sort based on rules YAML |
| `watch` | Daemon mode: auto-sort on file creation |
| `undo` | Revert last N operations |
| `template` | Generate starter rules from presets |
| `history` | Show operation log |
| `validate` | Validate rules YAML without executing |

---

## 4. CLI Commands

```bash
fileflow sort ~/Downloads --rules rules.yml --dry-run
fileflow watch ~/Downloads --rules rules.yml --daemon
fileflow undo --last 10
fileflow template --preset developer --output rules.yml
fileflow history --limit 20
fileflow validate rules.yml
```

---

## 5. Rules YAML Schema

```yaml
version: "1.0"
rules:
  - name: "Images"
    match:
      extensions: [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"]
    action:
      move: "~/Pictures/{YYYY}/{MM}/"
      rename: "{stem}_{timestamp}{ext}"

  - name: "Documents"
    match:
      extensions: [".pdf", ".docx", ".txt", ".md"]
      patterns: ["*.pdf", "report_*"]
    action:
      move: "~/Documents/{YYYY}/"

  - name: "Archives"
    match:
      extensions: [".zip", ".tar.gz", ".rar", ".7z"]
    action:
      move: "~/Archives/"

  - name: "Screenshots"
    match:
      regex: "(?i)^(Screen Shot|Screenshot|スクショ).*"
    action:
      move: "~/Pictures/Screenshots/{YYYY}/{MM}/"

  - name: "Old files"
    match:
      older_than_days: 30
    action:
      move: "~/Downloads/Old/{YYYY}/"
```

**Variables:** `{YYYY}`, `{MM}`, `{DD}`, `{timestamp}`, `{stem}`, `{ext}`, `{name}`

---

## 6. Architecture

```
fileflow/
├── src/fileflow/
│   ├── __init__.py
│   ├── __main__.py          # entry point
│   ├── cli.py               # argparse commands
│   ├── sorter.py            # core sorting engine
│   ├── rules.py             # YAML rule parser & validator
│   ├── watcher.py           # watchdog daemon
│   ├── history.py           # SQLite undo log
│   ├── templates.py         # preset generators
│   └── utils.py             # path/date helpers
├── tests/
│   ├── test_sorter.py
│   ├── test_rules.py
│   ├── test_history.py
│   └── fixtures/
├── presets/
│   ├── developer.yml
│   ├── designer.yml
│   ├── writer.yml
│   └── photos.yml
├── scripts/
│   └── install.sh
├── docs/
│   └── README.ja.md
├── README.md
├── HEADER.svg               # original SVG header illustration
├── THIRD_PARTY_LICENSES.md
├── LICENSE
├── pyproject.toml
└── .github/
    └── workflows/
        └── ci.yml
```

---

## 7. Presets

| Preset | Use Case |
|--------|----------|
| `developer` | Sorts code archives, logs, binaries, screenshots |
| `designer` | Sorts PSD, AI, PNG, JPG, font files, mockups |
| `writer` | Sorts MD, DOCX, PDF, research clips |
| `photos` | Sorts RAW, JPG, PNG by EXIF date or filename date |

---

## 8. Test Plan

- Unit tests for each rule matcher (extension, regex, date, pattern)
- Integration test: sort command with temp directory
- History test: undo after sort
- Watcher test: file creation event handling (mocked)
- Validation test: invalid YAML rejection

Coverage target: 85%+

---

## 9. README Specification

### Header
- **Original SVG** (`HEADER.svg`) embedded in repo, referenced via raw GitHub URL
- No external image host dependencies (no imgur, no external CDN)
- Capsule-render header: type=`wave`, color=`timeAuto`, height=`200`
- Title: `fileflow`, desc: `Declarative file organizer — sort by rules, not by hand`

### Badges
- Python version, License MIT, PyPI (placeholder), CI status
- All badges use shields.io with `badge/label-msg-color?style=flat-square`

### Sections
1. Demo (asciinema or terminal screenshot)
2. Installation (`pip install fileflow` or `pip install .`)
3. Quick Start (3 commands)
4. Rule Examples
5. Presets
6. Undo & Safety
7. Daemon Mode
8. Contributing
9. License

### i18n
- Japanese README (`README.ja.md`) included

---

## 10. Dependencies

```
pyyaml>=6.0
watchdog>=3.0
click>=8.0
rich>=13.0
```

Dev:
```
pytest>=7.0
pytest-cov>=4.0
black>=23.0
ruff>=0.1.0
```

---

## 11. Self-Check

- [x] CLI tool with clear commands
- [x] YAML-declarative rules (no code needed to configure)
- [x] Dry-run safety first
- [x] Undo support
- [x] Watchdog daemon mode
- [x] Presets for quick start
- [x] README with original SVG header (no external image dependencies)
- [x] Japanese README included
- [x] Tests with 85%+ coverage
- [x] MIT license, no GPL/AGPL deps
- [x] pyproject.toml modern packaging
