# unpack_bundle.py
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).parent
BUNDLE_PATH = PROJECT_ROOT / "bundle.txt"

HEADER_PATTERN = re.compile(r"^=== FILE: (.+) ===$")


def main() -> None:
    if not BUNDLE_PATH.exists():
        print(f"bundle.txt が見つかりません: {BUNDLE_PATH}")
        return

    current_name = None
    buffer = []

    def flush():
        nonlocal current_name, buffer
        if current_name is None:
            return
        out_path = PROJECT_ROOT / current_name
        out_path.write_text("".join(buffer), encoding="utf-8")
        print(f"Wrote: {out_path}")
        current_name = None
        buffer = []

    with BUNDLE_PATH.open(encoding="utf-8") as f:
        for line in f:
            m = HEADER_PATTERN.match(line.rstrip("\n"))
            if m:
                # 直前のファイルを出力
                flush()
                current_name = m.group(1)
            else:
                if current_name is not None:
                    buffer.append(line)

    # 最後のファイルを出力
    flush()

    print("すべてのファイルを展開しました。")


if __name__ == "__main__":
    main()