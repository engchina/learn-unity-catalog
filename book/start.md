# 注文台帳を登録する前に

神田店と上野店の注文が一枚の CSV で届きました。分析担当者は、それが置かれたディレクトリ名を知らなくても「売上の注文表」を開きたいと言います。本書では、注文表を Unity Catalog に登録し、名前を指定して明細を読み、売上を検算します。

## カタログ、テーブル、クライアントの役割

| 登場するもの | 書店では何を指すか | 何が分かるか |
| --- | --- | --- |
| Unity Catalog | 表の登録先 | 名前、所属、列、保存場所 |
| Delta テーブル | 注文明細と変更履歴を持つファイル群 | ある版に含まれる注文 |
| Python クライアント | 登録先とファイルの両方に接続する読み手 | 指定した表の明細と集計結果 |

たとえば bookshop.sales.orders を開くとき、Python はまずカタログにこの名前を尋ねます。返事には保存場所が含まれます。次にその場所を Delta として開き、初めて「101 番は二冊」という明細を読み取れます。名前の問い合わせとファイルの読み取りには、それぞれ別の成功条件があります。

## 全章で追う問い

初級編では、元の六件が名前から正しく読めるかを確かめます。中級編では、初回集計時の基準を残してから四月四日の 107 番を追記します。上級編では、翌朝の担当者が締め時点の数字をもう一度計算し、その差を一件の注文で説明します。

## WSL の端末から始める

Python 3.12（venv を含む）、Git、Podman、curl が使える Ubuntu を用意します。端末で git、podman、python3.12 が使えることを確認し、作業用ディレクトリに移動します。すでに教材を取得している場合は、そのディレクトリへ移動してください。

```bash
git clone https://github.com/engchina/learn-unity-catalog.git
cd learn-unity-catalog
ls data/orders.csv tools/run.py
```

二つのファイルが見えたら、以後のコマンドはここで実行します。次はサービス側とクライアント側を別々に準備します。

<!-- page -->

# サーバーに最初の問い合わせを送る

教材では公式イメージを使い、認証を無効にした個人の端末用のインスタンスを起動します。ポート指定の左側が WSL 側の 18080、右側がコンテナ内の 8080 です。先頭に 127.0.0.1 を指定して手元の端末から接続します。

```bash
podman run -d --name uc-book \
  -p 127.0.0.1:18080:8080 \
  docker.io/unitycatalog/unitycatalog:v0.7.0
podman port uc-book
podman exec uc-book bin/uc catalog list --output jsonPretty
```

![起動と CLI によるサンプルの確認](../evidence/setup-server.png)

CLI はコマンドラインからカタログを操作するツールです。起動直後は数秒待ち、CLI の一覧で name が unity の登録を探してください。次のコマンドで、ホスト側からも同じカタログが見えることを確認します。

```bash
UC_URL=http://127.0.0.1:18080/api/2.1/unity-catalog
curl -fsS "$UC_URL/catalogs"
```

接続を拒否されたら podman ps で状態、podman logs uc-book で起動の経過を調べます。名前が使用中なら、同じ教材用コンテナを再利用する場合に限り podman start uc-book で起動します。ほかの実習のコンテナを消す必要はありません。

<!-- page -->

# 最初のコードを動かす

次は WSL の Python を準備します。仮想環境は、この教材のライブラリをほかの仕事と分けてインストールするためのディレクトリです。サーバーの中で実行する必要はありません。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python --version
python -m pip list | grep -E '^(deltalake|pyarrow) '
```

![WSL の仮想環境とライブラリのバージョン](../evidence/setup-python.png)

Python が 3.12 系、deltalake が 1.2.1、pyarrow が 22.0.0 なら本書の検証条件とそろっています。新しい端末を開いた場合は、教材ディレクトリで activate をもう一度実行してください。

## 画面を見ながら進める

手順を一つずつ確認する場合は、次のコマンドを使います。手入力で学ぶ場合は、次ページへ進んでください。

```bash
python tools/run.py --step
```

各章には「操作前」「本文」「操作後」「章末演習」「もう一歩」の五段階があります。コードが表示されたら、何が変わるかを考えて Enter を押します。結果と原稿を見比べ、もう一度 Enter を押すと次の段階へ進みます。掲載図は、この端末画面から操作と結果に関係する部分を抜き出したものです。ID や保存場所は環境ごとに異なります。

一括で検算するときは --step を省略します。初回に --through 10 を加えると第10章までで止まります。次に最初から実行する際には、新しいカタログ名と保存先を指定してください。巻末に例があります。
