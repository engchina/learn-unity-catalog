"""原稿の Python ブロックを掲載順に実行し、出力と成否を記録する。"""
import argparse
import contextlib
import io
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from labs.support import CAT, PATH, api
from urllib.error import HTTPError

parser = argparse.ArgumentParser()
parser.add_argument("--through", type=int, default=30, choices=range(1, 31))
parser.add_argument("--step", action="store_true", help="各章の実行結果で一時停止する")
args = parser.parse_args()
try:
    api("GET", "catalogs/" + CAT)
except HTTPError as err:
    if err.code != 404:
        raise
else:
    sys.exit(f"{CAT} は使用中です。BOOK_CATALOG に新しい名前を指定してください。")
if PATH.parent.exists():
    sys.exit("BOOK_STORE に未使用のディレクトリを指定してください。")
env = {}
exec("from labs.support import *", env)
out = root / "evidence"
out.mkdir(exist_ok=True)
for path in sorted((root / "chapters").glob("*.md"))[:args.through]:
    blocks = re.findall(r"^```python\n(.*?)^```", path.read_text(), re.M | re.S)
    assert len(blocks) == 2, path
    result = {}
    for tag, code in zip(("本文", "章末演習"), blocks):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            exec(compile(code, str(path), "exec"), env)
        result[tag] = stream.getvalue().strip()
    (out / (path.stem + ".json")).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    if args.step:
        print("\033[2J\033[H", end="")
    print(path.read_text().splitlines()[0][2:])
    for label, value in result.items():
        print(f"【{label}】")
        print(value, flush=True)
    if args.step:
        input("確認したら Enter")
