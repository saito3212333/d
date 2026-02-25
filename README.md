## 行動変容タスク分析ダッシュボード

Streamlit 製のマルチページダッシュボードです。`tasks.csv` に蓄積したタスクログを読み込み、時間配分や自己規律（計画遂行能力）を可視化します。

### 1. uv での実行（推奨）

Python パッケージ管理に `uv` を使用する前提の構成です（`pyproject.toml` 準拠）。

```bash
cd visu-task

# 依存関係の解決・ロック
uv sync

# Streamlit アプリの起動
uv run streamlit run main.py
```

### 2. 通常の venv + pip での実行

`uv` を使わない場合の従来手順です。

```bash
cd visu-task
python -m venv .venv
source .venv/bin/activate  # Windows の場合: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run main.py
```

アプリと同じディレクトリに `tasks.csv` を配置するか、サイドバーの「CSVファイルパス」で任意のパスを指定してください。

### CSV フォーマット

`tasks.csv` は以下のカラムを持つことを想定しています（ヘッダーは日本語）:

- **日付**: `YYYY-MM-DD`
- **開始時刻**: `HH:MM`
- **終了時刻**: `HH:MM`
- **所要時間**: 小数の時間（例: 1.5）
- **プロジェクト名**: 文字列
- **サブタスク名**: 文字列
- **予定時間**: プロジェクト全体の予定時間（時間単位）
- **予定金額**: プロジェクト全体の報酬額（整数）


