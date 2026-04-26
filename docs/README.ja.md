<p align="center">
  <img src="https://raw.githubusercontent.com/izag8216/fileflow/main/HEADER.svg" alt="fileflow header" width="100%">
</p>

<h1 align="center">fileflow</h1>
<p align="center">
  <strong>宣言的ファイル整理ツール — 手作業ではなくルールで仕分けよう</strong>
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

## fileflow とは

**fileflow** は、YAMLルールに基づいてファイルを自動仕分けする軽量CLIツールです。Downloadsフォルダやデスクトップの整理を手作業で行う必要はもうありません。

ルールを一度定義すれば、`fileflow sort` で一括整理、または `fileflow watch` で常時監視できます。

---

## 主な機能

- **宣言的YAMLルール** — 拡張子、正規表現、日付パターン、globマッチ
- **dry-runで安全確認** — 実際に移動する前にプレビュー
- **undo対応** — SQLite履歴で誤操作を即座に復元
- **デーモンモード** — watchdogでファイル到着を自動検知・仕分け
- **ビルトインプリセット** — developer, designer, writer, photos
- **クロスプラットフォーム** — Python 3.9+, macOS / Linux / Windows

---

## インストール

```bash
pip install fileflow
```

またはソースから:

```bash
git clone https://github.com/izag8216/fileflow.git
cd fileflow
pip install -e ".[dev]"
```

---

## クイックスタート

### 1. プリセットを生成

```bash
fileflow template --preset developer --output rules.yml
```

### 2. プレビュー（dry-run）

```bash
fileflow sort ~/Downloads --rules rules.yml --dry-run
```

### 3. 実行

```bash
fileflow sort ~/Downloads --rules rules.yml
```

### 4. 新規ファイルの自動仕分け

```bash
fileflow watch ~/Downloads --rules rules.yml
```

---

## ルール例

```yaml
version: "1.0"
rules:
  - name: "画像"
    match:
      extensions: [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"]
    action:
      move: "~/Pictures/{YYYY}/{MM}/"

  - name: "スクリーンショット"
    match:
      regex: "(?i)^(Screen Shot|Screenshot|スクショ).*"
    action:
      move: "~/Pictures/Screenshots/{YYYY}/{MM}/"

  - name: "古いダウンロード"
    match:
      older_than_days: 30
    action:
      move: "~/Downloads/Old/{YYYY}/"
```

**利用可能なプレースホルダ:** `{YYYY}`, `{MM}`, `{DD}`, `{timestamp}`, `{stem}`, `{ext}`, `{name}`

---

## 利用可能なプリセット

| プリセット | 説明                                          |
|-----------|-----------------------------------------------|
| developer | アーカイブ、ログ、ISO、実行ファイル、スクリーンショット |
| designer  | PSD/AI、画像、フォント、モックアップ、パレット       |
| writer    | PDF、DOCX、Markdown、電子書籍、調査クリップ          |
| photos    | JPEG、PNG、RAW、日付別スクリーンショット             |

プリセット一覧:

```bash
fileflow template-list
```

---

## undo と安全機能

すべての移動は記録されます。直近10件を元に戻す:

```bash
fileflow undo --last 10
```

履歴の確認:

```bash
fileflow history --limit 20
```

---

## コマンド一覧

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

## コントリビューション

貢献を歓迎します。IssueやPull RequestをGitHubでお気軽にどうぞ。

1. リポジトリをフォーク
2. 機能ブランチを作成 (`git checkout -b feat/amazing`)
3. 変更をコミット
4. ブランチにプッシュ
5. Pull Requestを開く

---

## ライセンス

MIT License. [LICENSE](LICENSE) を参照してください。
