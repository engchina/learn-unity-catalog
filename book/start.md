# 実習環境を用意する

本書は、神田店と上野店の注文を預かった担当者が、六件の CSV から翌朝の締め報告までを仕上げる実習書です。前提は端末でコマンドを入力できることです。全章を同じ Python セッションの続きとして進めます。

## WSL にサーバーを立てる

WSL 2 上の Ubuntu、Python 3.12、Podman、curl を使います。以下はリポジトリのルートで実行してください。公式イメージのポートをループバックに公開します。認証を有効にしていない個人用の実習環境です。

```bash
podman run -d --name uc-book \
  -p 127.0.0.1:18080:8080 \
  docker.io/unitycatalog/unitycatalog:v0.7.0
curl -fsS http://127.0.0.1:18080/api/2.1/unity-catalog/catalogs
podman exec uc-book bin/uc catalog list --output jsonPretty
```

起動直後に接続が拒否されたら数秒待ち、curl を再実行します。応答に unity があれば準備完了です。CLI の一覧と REST の応答は同じメタデータを参照しています。公式入門の「サンプルの探索 → カタログ → スキーマ → 外部テーブル」という順をたどり、書き込みには再現可能な注文 CSV を使います。

## Python を準備する

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/run.py --step
```

各章で本文と解答例を実行し、Enter で次の章に進みます。途中まで試すには、初回の起動時に --through 10 のように上限を指定します。最後まで一括実行する場合は --step を省略します。画面の結果と evidence 内の記録を照合できます。
