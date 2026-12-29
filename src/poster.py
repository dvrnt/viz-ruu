"""Run with Python and Playwright Chromium. No network or web project required."""
import json
import re
from html import escape
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'data/unggahan.json').read_text('utf8'))
tokens = dict(re.findall(r'--([\w-]+): ([^;]+);', (ROOT / 'design/tokens.css').read_text()))
posts = data['posts']
phrase, tag = data['phrase'], data['tag']
before = [p for p in posts if p['delta'] < 0]
after = [p for p in posts if p['delta'] > 0]
reference, example = [p for p in posts if p['delta'] in (0, 7)]
assert reference['handle'] == 'AyanaHumairah' and reference['time'] == '09:56:32'
assert data['date'] == '2026-04-17' and data['timezone'] == 'Asia/Jakarta'
assert len(posts) == 144 and len({p['handle'].lower() for p in posts}) == 142


def accounts(group):
    return {p['handle'].casefold() for p in group}


matching = [p for p in before + after if phrase.casefold() in p['text'].casefold()]
early = accounts(before)
late = accounts(matching) - early
window = [p for p in matching if abs(p['delta']) <= 92]
following = accounts(window) - early
assert (len(matching), len(early), len(late), len(accounts(matching))) == (137, 37, 98, 135)
assert len(window) == len(accounts(window)) == 55 and len(following) == 18
assert sum(p['delta'] == -92 for p in window) == 6
assert window[0]['time'] == '09:55:00' and posts[-1]['time'] == '11:40:50'
assert all(tag.casefold() in p['text'].casefold() for p in posts)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350" xml:space="preserve">']
add = svg.append


def rect(x, y, w, h, color):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{tokens[color]}"/>')


def label(x, y, body, size=26, color='ink', weight=400, font='sans', attrs=''):
    add(f'<text x="{x}" y="{y}" font-family="{tokens["print-" + font]}" font-size="{size}" font-weight="{weight}" fill="{tokens[color]}" {attrs}>{body}</text>')


def dot(x, y, filled=True, r=9):
    fill = tokens['blue' if filled else 'white']
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{tokens["blue"]}" stroke-width="2"/>')


def diamond(x, y):
    add(f'<path d="M{x} {y-14}l14 14 -14 14 -14 -14Z" fill="{tokens["orange"]}"/>')


def quote(post, y, lines):
    assert ''.join(lines) == post['text']
    instruction = post is reference
    color = 'orange' if instruction else 'blue'
    (diamond if instruction else dot)(82, y-9)
    label(110, y, post['time'], 28, color, 700)
    label(268, y, '@' + post['handle'], 28, 'ink', 600)
    label(1012, y, 'INSTRUKSI' if instruction else '+7 DETIK', 23, color, 700, attrs='text-anchor="end" letter-spacing="2"')
    add(f'<g id="post-{post["id"]}" style="white-space:pre">')
    for i, line in enumerate(lines):
        body = escape(line).replace(tag, f'<tspan fill="{tokens["tag"]}" font-weight="700">{tag}</tspan>')
        body = body.replace(phrase, f'<tspan class="phrase" font-weight="700">{phrase}</tspan>')
        label(68, y+48+i*39, body, 33)
    add('</g>')


rect(0, 0, 1080, 1350, 'paper')
for col, count in enumerate([1, 3, 2]):
    for row in range(count):
        dot(72+col*13, 65-row*13, r=4)
label(120, 64, 'RUU KETENAGAKERJAAN', 23, 'blue', 700, attrs='letter-spacing="2"')
label(1012, 64, '17 April 2026  /  WIB', 25, 'muted', 600, attrs='text-anchor="end"')
rect(68, 92, 944, 2, 'ink')
label(64, 190, f'Satu frasa, {len(accounts(matching))} akun', 89, 'ink', 700, 'display', 'letter-spacing="-2"')
label(68, 250, f'“{phrase}”', 38, 'blue', 700)
label(68, 298, 'Enam akun pertama memakai frasa ini pada detik yang sama.', 32)
rect(0, 334, 1080, 392, 'white')
center = 'text-anchor="middle"'
for x, group, when in [(295, early, 'sebelum'), (785, following, 'setelah')]:
    label(x, 395, f'{len(group)} akun', 46, 'blue', 700, 'display', center)
    label(x, 433, f'92 detik {when} instruksi', 27, 'muted', 600, attrs=center)
rect(539, 368, 2, 244, 'orange')
rect(80, 612, 920, 2, 'edge')
for delta in range(-90, 91, 10):
    rect(539+5*delta, 614, 2, 8, 'edge')
# Keep exact seconds on x. Reuse the lowest vacant row to avoid overprinting.
rows = []
add('<g id="timeline">')
for post in window:
    x = 540 + 5*post['delta']
    row = next((i for i, last in enumerate(rows) if x-last >= 15), len(rows))
    if row == len(rows):
        rows.append(x)
    rows[row] = x
    y = 598 - 16*row
    assert y >= 450
    add(f'<g><title>{post["time"]} @{escape(post["handle"])}</title>')
    dot(x, y, r=5.5)
    add('</g>')
add('</g>')
diamond(540, 613)
label(68, 654, window[0]['time'], 27, 'ink', 700)
label(540, 654, reference['time'], 27, 'orange', 700, attrs=center)
label(1012, 654, '09:58:04', 27, 'ink', 700, attrs='text-anchor="end"')
dot(80, 691, r=6)
label(103, 700, '1 titik = 1 akun yang memakai frasa', 26)
diamond(745, 691)
label(771, 700, 'Instruksi', 26, 'orange', 700)
quote(reference, 780, ['tambahkan  '+tag+' ', phrase+' dalam narasi'])
rect(68, 903, 944, 2, 'rule')
quote(example, 951, ['Menuju regulasi seimbang, Apindo dan KSPDI sepakat ', 'bedah bersama RUU ketenagakerjaan. ', tag+' ', phrase])
rect(68, 1154, 944, 2, 'ink')
label(68, 1202, posts[-1]['time'], 28, 'blue', 700)
label(222, 1202, f'{len(early)} akun sebelum instruksi + {len(late)} akun lain setelahnya', 29, 'ink', 700)
label(68, 1245, f'Frasa muncul dalam {len(matching)} unggahan, di luar instruksi.', 28)
label(68, 1285, 'Urutan waktu tidak membuktikan hubungan sebab akibat.', 27, 'ink', 600)
label(68, 1324, 'Sumber: Arsip X, 144 unggahan dari 142 akun, termasuk satu instruksi.', 24, 'muted')
add('</svg>')

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=2)
    page.set_content(''.join(svg))
    # Measure the local face, then bake plain editable SVG rectangles behind the words.
    for x, y, w, h in page.locator('.phrase').evaluate_all('els => els.map(e => {const b=e.getBBox();return [b.x,b.y,b.width,b.height]})'):
        rect(round(x)-4, round(y)+2, round(w)+8, round(h)-3, 'marker')
    svg.insert(2, svg.pop())
    svg.insert(2, svg.pop())
    output = ROOT / 'infografik.svg'
    output.write_text('\n'.join(svg)+'\n', encoding='utf8')
    page.goto(output.as_uri())
    for post in (reference, example):
        assert ''.join(page.locator(f'#post-{post["id"]} text').all_text_contents()) == post['text']
    for item in page.locator('text').all():
        b = item.bounding_box()
        assert b['x'] >= 50 and b['x']+b['width'] <= 1030, (item.text_content(), b)
    page.screenshot(path=ROOT / 'infografik.png')
    page.pdf(path=ROOT / 'infografik.pdf', width='1080px', height='1350px', print_background=True)
    browser.close()
