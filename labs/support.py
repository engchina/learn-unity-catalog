"""書店実習で共有する入出力。章のコードはリポジトリ直下で実行する。"""
import csv
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote, urlencode, urlsplit
from urllib.request import Request, urlopen

import pyarrow as pa
import pyarrow.fs as fs
from deltalake import DeltaTable, write_deltalake

URL = os.getenv("UC_URL", "http://127.0.0.1:18080/api/2.1/unity-catalog")
ROOT = Path(__file__).resolve().parents[1]
STORE = Path(os.getenv("BOOK_STORE", str(ROOT / ".lab"))).resolve()
CAT = os.getenv("BOOK_CATALOG", "bookshop")
SCHEMA = f"{CAT}.sales"
NAME = f"{SCHEMA}.orders"
PATH = STORE / "orders"
FIELDS = [("id", "LONG", "long"), ("day", "STRING", "string"),
          ("shop", "STRING", "string"), ("book", "STRING", "string"),
          ("qty", "LONG", "long"), ("price", "LONG", "long")]

def api(method, endpoint, body=None, **query):
    address = URL + "/" + endpoint
    if query:
        address += "?" + urlencode(query)
    data = None if body is None else json.dumps(body).encode()
    req = Request(address, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=20) as response:
        raw = response.read()
    if method == "DELETE":
        return {}
    return json.loads(raw) if raw else {}

def source():
    with (ROOT / "data/orders.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for key in ("id", "qty", "price"):
            row[key] = int(row[key])
    return rows

def definition(name, path):
    cols = []
    for pos, (key, kind, spelling) in enumerate(FIELDS):
        cols.append(dict(name=key, type_name=kind, type_text=spelling,
                         type_json=json.dumps(dict(name=key, type=spelling,
                                              nullable=True, metadata={})),
                         nullable=True, position=pos))
    return dict(name=name, catalog_name=CAT, schema_name="sales",
                table_type="EXTERNAL", data_source_format="DELTA",
                storage_location=path.as_uri(), columns=cols)

def location(name=NAME):
    return api("GET", "tables/" + name)["storage_location"]

def read_snapshot(table):
    """WSL のローカルファイルを Arrow 標準のファイルシステムで読む。"""
    uri = urlsplit(table.table_uri)
    if uri.scheme not in ("", "file") or uri.netloc:
        raise ValueError("この実習ではローカルの file URI を指定してください。")
    path = unquote(uri.path) if uri.scheme else table.table_uri
    local = fs.SubTreeFileSystem(path, fs.LocalFileSystem())
    return table.to_pyarrow_dataset(filesystem=local).to_table(use_threads=False)

def order_rows(name=NAME, version=None):
    return read_snapshot(DeltaTable(location(name), version=version)).to_pylist()

def sales(rows):
    return sum(r["qty"] * r["price"] for r in rows)
