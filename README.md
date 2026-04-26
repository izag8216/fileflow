<p align="center">
  <img src="https://raw.githubusercontent.com/izag8216/fileflow/main/HEADER.svg" alt="fileflow header" width="100%">
</p>

<h1 align="center">fileflow</h1>
<p align="center">
  <strong>Declarative file organizer — sort by rules, not by hand</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/fileflow/">
    <img src="https://img.shields.io/badge/pypi-v0.1.0-blue?style=flat-square" alt="PyPI">
  </a>
  <a href="https://github.com/izag8216/fileflow/actions">
    <img src="https://img.shields.io/badge/tests-passing-brightgreen?style=flat-square" alt="Tests">
  </a>
  <a href="https://github.com/izag8216/fileflow/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License">
  </a>
  <img src="https://img.shields.io/badge/python-3.9%2B-blue?style=flat-square" alt="Python">
</p>

---

## What is fileflow?

**fileflow** is a lightweight, declarative CLI tool that organizes your files automatically based on YAML rules. No more manual sorting of Downloads, Desktop, or any cluttered folder.

Define rules once. Run `fileflow sort` or leave it watching in the background.

---

## Features

- **Declarative YAML rules** — extensions, regex, date patterns, glob matches
- **Dry-run first** — preview every move before it happens
- **Undo support** — SQLite-backed history; revert mistakes instantly
- **Daemon mode** — watchdog auto-sorts files as they arrive
- **Built-in presets** — developer, designer, writer, photos
- **Cross-platform** — Python 3.9+, macOS / Linux / Windows

---

## Installation

```bash
pip install fileflow
```

Or install from source:

```bash
git clone https://github.com/izag8216/fileflow.git
cd fileflow
pip install -e ".[dev]"
```

---

## Quick Start

### 1. Generate a preset

```bash
fileflow template --preset developer --output rules.yml
```

### 2. Preview (dry-run)

```bash
fileflow sort ~/Downloads --rules rules.yml --dry-run
```

### 3. Execute

```bash
fileflow sort ~/Downloads --rules rules.yml
```

### 4. Auto-sort new files

```bash
fileflow watch ~/Downloads --rules rules.yml
```

---

## Rule Examples

```yaml
version: "1.0"
rules:
  - name: "Images"
    match:
      extensions: [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"]
    action:
      move: "~/Pictures/{YYYY}/{MM}/"

  - name: "Screenshots"
    match:
      regex: "(?i)^(Screen Shot|Screenshot).*"
    action:
      move: "~/Pictures/Screenshots/{YYYY}/{MM}/"

  - name: "Old Downloads"
    match:
      older_than_days: 30
    action:
      move: "~/Downloads/Old/{YYYY}/"
```

**Placeholders:** `{YYYY}`, `{MM}`, `{DD}`, `{timestamp}`, `{stem}`, `{ext}`, `{name}`

---

## Available Presets

| Preset    | Description                                         |
|-----------|-----------------------------------------------------|
| developer | Archives, logs, ISOs, executables, screenshots      |
| designer  | PSD/AI, images, fonts, mockups, palettes            |
| writer    | PDF, DOCX, Markdown, ebooks, research clips         |
| photos    | JPEG, PNG, RAW, screenshots by date                 |

List presets:

```bash
fileflow template-list
```

---

## Undo & Safety

Every move is recorded. Undo the last 10 operations:

```bash
fileflow undo --last 10
```

View history:

```bash
fileflow history --limit 20
```

---

## Commands

```bash
fileflow sort <DIR> --rules <FILE> [--dry-run] [--verbose]
fileflow watch <DIR> --rules <FILE> [--dry-run] [--delay 2.0]
fileflow undo --last <N>
fileflow template --preset <NAME> --output <FILE>
fileflow template-list
fileflow history --limit <N>
fileflow validate <RULES_FILE>
```

---

## Contributing

Contributions are welcome. Please open an issue or pull request on GitHub.

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing`)
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## License

MIT License. See [LICENSE](LICENSE).

---

<p align="center">
  <a href="./README.ja.md">日本語 README</a>
</p>
