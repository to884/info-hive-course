"""教材の HTML に、同梱版 Fluent の CSS と任意の JS を埋め込む。"""

import argparse
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / "vendor" / "fluent2-html-replica"
CSS = "<!-- course:fluent-css -->"
JS = "<!-- course:fluent-js -->"


def embed(path: Path) -> None:
    original = path.read_text(encoding="utf-8")
    html = re.sub(r'<style id="course-fluent-css">.*?</style>', CSS, original, flags=re.S)
    html = re.sub(r'<script id="course-fluent-js">.*?</script>', JS, html, flags=re.S)
    if html.count(CSS) != 1 or html.count(JS) > 1:
        raise ValueError("教材には CSS の印を1つ、JS の印を使う場合は1つ置いてください。")

    license_text = (SKILL / "LICENSE").read_text(encoding="utf-8")
    css = (SKILL / "assets/fluent2.css").read_text(encoding="utf-8")
    # 配布 CSS・JS はそれぞれ上流の THIRD-PARTY NOTICES を含む。
    html = html.replace(CSS, f'<style id="course-fluent-css">\n/*!\n{license_text}*/\n{css}</style>')
    if JS in html:
        js = (SKILL / "assets/fluent2.js").read_text(encoding="utf-8")
        html = html.replace(JS, f'<script id="course-fluent-js">\n{js}</script>')

    if html == original:
        return
    if os.name == "nt" and not path.stat().st_mode & stat.S_IWRITE:
        raise PermissionError(f"教材は読み取り専用です。{path}")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as draft:
        temp_path = Path(draft.name)
    try:
        temp_path.write_text(html, encoding="utf-8", newline="\n")
        shutil.copymode(path, temp_path)
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path, help="教材 HTML のパス")
    args = parser.parse_args()
    try:
        embed(args.html)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"教材の埋め込みに失敗しました。{exc}\n")
