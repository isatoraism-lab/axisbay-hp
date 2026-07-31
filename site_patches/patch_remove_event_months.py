from pathlib import Path
import re

ROOT = Path("dist")

# 犯罪イベント（島取り・エアドロップ等）は月をまたいでも同じ定期日程で運用するため、
# 「7月は」「7月：」「開催日（7月）」など月限定に見える表記を削除します。
MONTH_PATTERNS = [
    ("7月は第2水曜日 22:00開始", "第2水曜日 22:00開始"),
    ("7月は第2水曜日22時開始", "第2水曜日22時開始"),
    ("7月：第2水曜日 22:00開始", "第2水曜日 22:00開始"),
    ("7月：第2水曜日22時開始", "第2水曜日22時開始"),
    ("７月は第2水曜日 22:00開始", "第2水曜日 22:00開始"),
    ("７月は第2水曜日22時開始", "第2水曜日22時開始"),
    ("７月：第2水曜日 22:00開始", "第2水曜日 22:00開始"),
    ("７月：第2水曜日22時開始", "第2水曜日22時開始"),

    # 犯罪イベントルール内の表セルなど、開催日の項目名に月が残るケース。
    ("開催日（7月）", "開催日"),
    ("開催日（７月）", "開催日"),
    ("開催日(7月)", "開催日"),
    ("開催日(７月)", "開催日"),
    ("開催日　（7月）", "開催日"),
    ("開催日　（７月）", "開催日"),
]

MONTH_REGEXES = [
    (re.compile(r"[0-9０-９]{1,2}月は(第[一二三四五１２３４５0-9]+水曜日\s*22[:：]00開始)"), r"\1"),
    (re.compile(r"[0-9０-９]{1,2}月は(第[一二三四五１２３４５0-9]+水曜日\s*22時開始)"), r"\1"),
    (re.compile(r"[0-9０-９]{1,2}月[：:](第[一二三四五１２３４５0-9]+水曜日\s*22[:：]00開始)"), r"\1"),
    (re.compile(r"[0-9０-９]{1,2}月[：:](第[一二三四五１２３４５0-9]+水曜日\s*22時開始)"), r"\1"),
    (re.compile(r"開催日\s*[（(]\s*[0-9０-９]{1,2}月\s*[）)]"), "開催日"),
]

TARGETS = [
    ROOT / "index.html",
    ROOT / "about.html",
    ROOT / "crime.html",
    ROOT / "events.html",
    ROOT / "rules.html",
    ROOT / "assets/js/search-index.js",
    ROOT / "rules/crime-events.html",
]


def patch_text(text: str) -> str:
    for before, after in MONTH_PATTERNS:
        text = text.replace(before, after)
    for pattern, repl in MONTH_REGEXES:
        text = pattern.sub(repl, text)
    return text


def main() -> None:
    for path in TARGETS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new_text = patch_text(text)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")


if __name__ == "__main__":
    main()
