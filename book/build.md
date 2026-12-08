# PDF の作り方

リポジトリのルートで、本文と掲載画像を同じ版にそろえてから実行します。Python 3.12、Noto Serif CJK JP と Noto Sans CJK JP を使用します。Chromium がすでにある場合は BOOK_CHROMIUM で実行ファイルを指定できます。

```bash
python -m pip install -r book/requirements.txt
python -m playwright install chromium
python tools/publish.py
```

B5 判の PDF が book/unity-catalog-ja.pdf に作成されます。製本時に画像の読み込みと本文領域の境界を検査します。各章の図は「python tools/run.py --step」 を実行し、該当のコードを Enter で実行してから次へ進むまでの端末を撮影したものです。

紙面では本文にコードを組み、図には実行結果を拡大して載せます。章ごとの図の切り出し位置は、端末の幅と「Enter で実行」から次の入力待ちまでの高さの比として screen-ratios.json に記録しています。
