# 再実行と切り分け

### 別のポートで起動するには

18080 が使用中なら、コンテナの起動時にホスト側ポートを変更し、UC_URL に API の基点を指定します。たとえば 18082 を使う場合は、3ページの起動コマンドのコンテナ名とポートの指定を次のように変更します。

```bash
podman run -d --name uc-book-alt \
  -p 127.0.0.1:18082:8080 \
  docker.io/unitycatalog/unitycatalog:v0.7.0
export UC_URL=http://127.0.0.1:18082/api/2.1/unity-catalog
```

既定の接続先に戻すには unset UC_URL を実行します。

### 初めからやり直すには

途中まで登録した名前やデータを誤って上書きしないよう、実習スクリプトは使用済みのカタログや保存先を検出すると開始前に停止します。別の組み合わせを指定してから再実行してください。実行結果の JSON は直近の実行で更新されます。PNG は刊行時の記録です。

```bash
BOOK_CATALOG=bookshop_second BOOK_STORE="$PWD/.lab-second" \
  python tools/run.py
```

### 名前は見えるのに明細を読めないとき

テーブルの GET が 404 なら、親カタログとスキーマの一覧から名前をたどります。GET が成功してファイルの読み取りだけが失敗するなら、storage_location の URI を確認し、Python から同じ場所が見えるか点検します。WSL の file URI は、別のホストからは通常そのまま使えません。

### 実習を終えるとき

本書の専用コンテナを停止するには podman stop uc-book、続きを試すには podman start uc-book を使います。登録情報は同じコンテナの中に残ります。実習を終えて登録情報を破棄するときだけ、停止後に podman rm uc-book を実行します。別名のコンテナを使った場合は、その名前に読み替えます。明細と報告書は WSL 側の保存先に残ります。

<!-- page -->

# 原典と検証環境

Unity Catalog OSS 0.7.0 の公式入門を基に、操作を REST と Delta クライアントに展開しました。書店の六件は learn-spark の data/orders.csv から引き継いでいます。刊行版は WSL 上で全30章の五段階を掲載順に実行し、操作前・本文・章末演習の端末を撮影しました。

- [Unity Catalog 公式入門](https://docs.unitycatalog.io/tutorials/getting-started)
- [Unity Catalog OSS ソース](https://github.com/unitycatalog/unitycatalog/tree/v0.7.0)
- [元の書店注文データ](https://github.com/engchina/learn-spark/blob/83f7054f1209b12d8fe1271af01f6ab993b11fc8/data/orders.csv)

## 紙の本から実習を始めるには

教材一式は次のリポジトリで公開しています。README の目次から各章の原稿を開くと、図の入力部分も含めた端末画面を拡大して確認できます。参照用の実行記録は evidence にあります。

```text
https://github.com/engchina/learn-unity-catalog
```

章のコードは前の章で作成したカタログやデータを引き継ぎます。途中の章を復習するときは、新しいカタログ名と保存先を使い、--through に目的の章番号を指定して第1章から再実行してください。
