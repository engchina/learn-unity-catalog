"""書店実習で共有する入出力。章のコードはリポジトリ直下で実行する。"""
import csv
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pyarrow as pa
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

def order_rows(name=NAME, version=None):
    return DeltaTable(location(name), version=version).to_pyarrow_table().to_pylist()

def sales(rows):
    return sum(r["qty"] * r["price"] for r in rows)
