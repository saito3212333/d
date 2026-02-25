# make_bundle.py
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent

# お引っ越ししたいファイルだけを列挙
FILES = [
    "main.py",
    "data_loader.py",
    "overview.py",
    "analysis.py",
    "pyproject.toml",
    "requirements.txt",
    "unpack.py",
    "README.md",
    # 必要なら "tasks.csv" も追加（ただし社内で別データを使うなら不要）
]

BUNDLE_PATH = PROJECT_ROOT / "bundle.txt"


def main() -> None:
    lines = []
    for name in FILES:
        path = PROJECT_ROOT / name
        if not path.exists():
            print(f"WARNING: {name} が見つかりません。スキップします。")
            continue

        lines.append(f"=== FILE: {name} ===\n")
        text = path.read_text(encoding="utf-8")
        # 末尾に必ず改行をつけておくと安全
        if not text.endswith("\n"):
            text += "\n"
        lines.append(text)
        lines.append("\n")  # ファイル間の空行

    BUNDLE_PATH.write_text("".join(lines), encoding="utf-8")
    print(f"bundle.txt を出力しました: {BUNDLE_PATH}")


if __name__ == "__main__":
    main()