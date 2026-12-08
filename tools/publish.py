"""B5 判の原稿を組み、画像と版面を確かめて PDF に出力する。"""
import html
import os
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
book = root / "book"
files = sorted((root / "chapters").glob("*.md"))
assert len(files) == 30
parts = ["初級編", "中級編", "上級編"]
subtitles = ["名前を付けて注文を読む", "登録を運用し、売上を照合する", "変更を検証し、締めを再現する"]
sheets = ['<section class="sheet cover"><div class="kicker">データ基盤実習叢書　／　書店の注文台帳</div>'
          '<h1>書店の注文で学ぶ<br>Unity Catalog</h1><p>六件の明細から、翌朝の締め報告まで</p>'
          '<div class="imprint">Unity Catalog OSS 0.7.0　／　WSL 実機検証版<br>初級・中級・上級　全30章</div></section>']

def render(source):
    return markdown.markdown(source, extensions=["fenced_code", "tables"])

def sheet(content, label, anchor="", style=""):
    page = len(sheets) + 1
    sheets.append(f'<section class="sheet {style}" id="{anchor}"><header>{label}</header>'
                  f'<main>{content}</main><footer><span>書店の注文で学ぶ Unity Catalog</span>'
                  f'<b>{page}</b></footer></section>')

for filename in ("start", "reading"):
    sheet(render((book / f"{filename}.md").read_text()), "はじめに　／　実習の手引き")
titles = [p.read_text().splitlines()[0].split("　", 1)[1] for p in files]
for idx, part in enumerate(parts):
    content = f'<div class="part">目次　／　第{idx+1}部</div><h1>{part}</h1><p>{subtitles[idx]}</p>'
    for pos in range(idx * 10, idx * 10 + 10):
        content += (f'<a href="#ch{pos+1}"><b>{pos+1:02}</b>{html.escape(titles[pos])}'
                    f'<small>{7+pos}</small></a>')
    sheet(content, "目次", style="toc")
for i, path in enumerate(files):
    n = i + 1
    body = path.read_text().split("\n", 1)[1].split("## 実行画面")[0].strip()
    pic = (root / "evidence" / f"{n:02}.png").as_uri()
    label = f'第{n}章　／　{parts[i//10]}'
    content = (f'<div class="part">第{n:02}章</div><h1>{html.escape(titles[i])}</h1>' + render(body)
               + f'<figure><img src="{pic}" alt="端末の実行結果"><figcaption>図 {n}　'
                 'WSL の実行画面。上段が本文、下段が章末演習の結果。</figcaption></figure>')
    sheet(content, f'{parts[i//10]}　／　{subtitles[i//10]}', f'ch{n}')
sheet(render((book / "operations.md").read_text()), "巻末　／　再実行と参考資料")
proof = root / ".book-build" / "proof.html"
proof.parent.mkdir(exist_ok=True)
proof.write_text('<!doctype html><html lang="ja"><meta charset="utf-8"><title>書店の注文で学ぶ Unity Catalog</title><style>'
                 + (book / "print.css").read_text() + '</style>' + ''.join(sheets) + '</html>')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("BOOK_CHROMIUM"))
    page = browser.new_page()
    page.goto(proof.as_uri())
    page.evaluate('document.fonts.ready')
    checks = page.evaluate("""() => {
        if ([...document.images].some(img => !img.complete || !img.naturalWidth))
            throw Error('図版を読み込めません');
        return [...document.querySelectorAll('main')].map(main => {
            let scale = 1;
            const limit = main.nextElementSibling.getBoundingClientRect().top - 12;
            while (main.getBoundingClientRect().bottom > limit && scale > .78) {
                scale -= .01;
                main.style.zoom = scale;
            }
            if (main.getBoundingClientRect().bottom > limit || main.scrollWidth > main.clientWidth+2)
                throw Error('版面超過 ' + main.innerText.slice(0,50));
            return scale;
        })
    }""")
    page.pdf(path=str(book / "unity-catalog-ja.pdf"), prefer_css_page_size=True,
             print_background=True, tagged=True, outline=True)
    print(f"{len(sheets)} ページ、最小倍率 {min(checks):.2f}")
    browser.close()
