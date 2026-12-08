# 書店の注文で学ぶ Unity Catalog

神田店と上野店の六件の注文を、名前で探せる Delta テーブルに登録します。初回の締めから一件の追加注文、翌朝の再検証までを追う、Unity Catalog OSS 0.7.0 対応の日本語ハンズオンです。

**[書籍 PDF を開く](book/unity-catalog-ja.pdf)**　·　[環境の準備](book/start.md)　·　[手入力の進め方と注文票](book/reading.md)　·　[再実行と切り分け](book/operations.md)

次の目次を上から順に進めてください。各章を「操作前の観察 → 本文 → 操作後の確認 → 章末演習 → もう一歩」の順に進めます。何を手掛かりに判断すればよいか、実際に操作した画面と検算で確かめます。


## 初級編　名前を付けて注文を読む

- [第1章　カタログに接続する](chapters/01.md)
- [第2章　名前を一段ずつたどる](chapters/02.md)
- [第3章　書店のカタログを作る](chapters/03.md)
- [第4章　売上用のスキーマを設ける](chapters/04.md)
- [第5章　注文票の粒度を読む](chapters/05.md)
- [第6章　注文票を Delta に書く](chapters/06.md)
- [第7章　外部テーブルを登録する](chapters/07.md)
- [第8章　名前から注文を開く](chapters/08.md)
- [第9章　列の順序と型を点検する](chapters/09.md)
- [第10章　初日の売上を検算する](chapters/10.md)

## 中級編　登録を運用し、売上を照合する

- [第11章　表に業務上の説明を付ける](chapters/11.md)
- [第12章　登録名の衝突を扱う](chapters/12.md)
- [第13章　スキーマの説明を更新する](chapters/13.md)
- [第14章　登録漏れを一覧で見つける](chapters/14.md)
- [第15章　店別の締め額を突き合わせる](chapters/15.md)
- [第16章　ボリュームに納品場所を登録する](chapters/16.md)
- [第17章　締め報告をファイルに残す](chapters/17.md)
- [第18章　追加の注文を一件受ける](chapters/18.md)
- [第19章　締め時点の数字を再現する](chapters/19.md)
- [第20章　変更履歴を読む](chapters/20.md)

## 上級編　変更を検証し、締めを再現する

- [第21章　締め処理の読み取り版を固定する](chapters/21.md)
- [第22章　店舗別の差分を説明する](chapters/22.md)
- [第23章　再送された明細を識別する](chapters/23.md)
- [第24章　列定義のずれを検出する](chapters/24.md)
- [第25章　検証用の名前空間を分ける](chapters/25.md)
- [第26章　登録を外した後のデータを確認する](chapters/26.md)
- [第27章　同じパスから登録を復元する](chapters/27.md)
- [第28章　公開候補の合格条件を定める](chapters/28.md)
- [第29章　引き継ぎ用の締め記録を作る](chapters/29.md)
- [第30章　締め報告を再検証する](chapters/30.md)

## 再現と出典

- [実習の補助コード](labs/support.py) ／ [原稿の実行器](tools/run.py)
- [製本手順](book/build.md) ／ [原典と実行環境](book/operations.md)
- 本教材の新規原稿・プログラム・図版は [Apache License 2.0](LICENSE) で公開します。サンプル CSV の出典は [learn-spark](https://github.com/engchina/learn-spark/blob/83f7054f1209b12d8fe1271af01f6ab993b11fc8/data/orders.csv) です。
