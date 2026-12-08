"""B5 判の原稿を組み、画像と版面を確かめて PDF に出力する。"""
import html
import json
import os
import re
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
          '<div class="imprint">Unity Catalog OSS 0.7.0　／　改訂版　／　WSL 実機検証<br>初級・中級・上級　全30章</div></section>']

def render(source):
    return markdown.markdown(source, extensions=["fenced_code", "tables"])

def sheet(content, label, anchor="", style=""):
    page = len(sheets) + 1
    sheets.append(f'<section class="sheet {style}" id="{anchor}"><header>{label}</header>'
                  f'<main>{content}</main><footer><span>書店の注文で学ぶ Unity Catalog</span>'
                  f'<b>{page}</b></footer></section>')

screen_ratios = json.loads((book / "screen-ratios.json").read_text())

def print_markdown(source):
    source = source.replace("../evidence/", (root / "evidence").as_uri() + "/")
    # The downloadable book can be read away from the repository.
    source = re.sub(r"^\[この章の実行記録\].*$", "", source, flags=re.M)
    def size_screenshot(match):
        name = match[1].rsplit("/", 1)[-1]
        if name not in screen_ratios:
            return match[0]
        return f'class="screen-result" style="aspect-ratio:{screen_ratios[name]}" {match[0]}'
    return re.sub(r'src="([^"]+)"', size_screenshot, render(source))


for filename in ("start", "reading"):
    for section in (book / f"{filename}.md").read_text().split("<!-- page -->"):
        sheet(print_markdown(section), "はじめに　／　実習の手引き")

titles = [p.read_text().splitlines()[0].split("　", 1)[1] for p in files]
chapters = [p.read_text().split("\n", 1)[1].split("<!-- page -->") for p in files]
first_page = len(sheets) + len(parts) + 1
starts = []
for sections in chapters:
    starts.append(first_page)
    first_page += len(sections)
for idx, part in enumerate(parts):
    content = f'<div class="part">目次　／　第{idx+1}部</div><h1>{part}</h1><p>{subtitles[idx]}</p>'
    for pos in range(idx * 10, idx * 10 + 10):
        content += (f'<a href="#ch{pos+1}"><b>{pos+1:02}</b>{html.escape(titles[pos])}'
                    f'<small>{starts[pos]}</small></a>')
    sheet(content, "目次", style="toc")
for n, sections in enumerate(chapters, 1):
    title = html.escape(titles[n-1])
    for index, section in enumerate(sections):
        content = print_markdown(section)
        if index == 0:
            content = f'<div class="part">第{n:02}章</div><h1>{title}</h1>' + content
        sheet(content, f'{parts[(n-1)//10]}　／　第{n}章　{title}', f'ch{n}' if index == 0 else f'ch{n}-{index+1}')
for section in (book / "operations.md").read_text().split("<!-- page -->"):
    sheet(print_markdown(section), "巻末　／　再実行と参考資料")
proof = root / ".book-build" / "proof.html"
proof.parent.mkdir(exist_ok=True)
proof.write_text('<!doctype html><html lang="ja"><meta charset="utf-8"><title>書店の注文で学ぶ Unity Catalog</title><style>'
                 + (book / "print.css").read_text() + '</style>' + ''.join(sheets) + '</html>')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("BOOK_CHROMIUM"))
    page = browser.new_page()
    page.emulate_media(media='print')
    page.goto(proof.as_uri())
    page.evaluate('document.fonts.ready')
    page.evaluate("""() => {
        if ([...document.images].some(img => !img.complete || !img.naturalWidth))
            throw Error('図版を読み込めません');
        const errors = [];
        for (const [i, main] of [...document.querySelectorAll('main')].entries()) {
            const limit = main.nextElementSibling.getBoundingClientRect().top - 9;
            const extra = main.getBoundingClientRect().bottom - limit;
            if (extra > 0) errors.push('p.' + (i+2) + ' 縦 ' + extra.toFixed(0) + 'px');
            for (const pre of main.querySelectorAll('pre')) {
                if (pre.scrollWidth > pre.clientWidth + 1) errors.push('p.' + (i+2) + ' コード行幅');
            }
        }
        if (errors.length) throw Error(errors.join(', '));
    }""")
    page.pdf(path=str(book / "unity-catalog-ja.pdf"), prefer_css_page_size=True,
             print_background=True, tagged=True, outline=True)
    print(f"{len(sheets)} ページ、全ページ等倍")
    browser.close()
