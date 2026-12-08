# 再実行と切り分け

**接続先を変える。** 18080 が使用中なら、コンテナの起動時にホスト側ポートを変更し、UC_URL に API の基点を指定します。掲載画面は既定の 18080 を使い、別の検証インスタンスは異なるポートで起動しました。

```bash
export UC_URL=http://127.0.0.1:18082/api/2.1/unity-catalog
```

**初めからやり直す。** 途中まで登録した名前やデータを誤って上書きしないよう、実行器は使用済みのカタログや保存先を検出すると開始前に停止します。別の組み合わせを指定してから再実行してください。実行結果の JSON は直近の実行で更新されます。PNG は刊行時の記録です。

```bash
BOOK_CATALOG=bookshop_second BOOK_STORE="$PWD/.lab-second" \
  python tools/run.py
```

**名前とファイルを切り分ける。** テーブルの GET が 404 なら、親カタログとスキーマの一覧から名前をたどります。GET が成功してファイルの読み取りだけが失敗するなら、storage_location の URI を確認し、Python から同じ場所が見えるか点検します。WSL の file URI は、別のホストからは通常そのまま使えません。

**片付ける。** 本書の専用コンテナを停止するには podman stop uc-book、続きを試すには podman start uc-book を使います。登録情報は同じコンテナの中に残ります。実習を終えて登録情報を破棄するときだけ、停止後に podman rm uc-book を実行します。外部テーブルと報告書はホストの BOOK_STORE に残ります。

## 原典と検証環境

Unity Catalog OSS 0.7.0 の公式入門を基に、操作を REST と Delta クライアントに展開しました。書店の六件は learn-spark の data/orders.csv から引き継いでいます。刊行版は WSL 上で全30章の五段階を掲載順に実行し、操作前・本文・章末演習の端末を撮影しました。

- [Unity Catalog 公式入門](https://docs.unitycatalog.io/tutorials/getting-started)
- [Unity Catalog OSS ソース](https://github.com/unitycatalog/unitycatalog/tree/v0.7.0)
- [元の書店注文データ](https://github.com/engchina/learn-spark/blob/83f7054f1209b12d8fe1271af01f6ab993b11fc8/data/orders.csv)
