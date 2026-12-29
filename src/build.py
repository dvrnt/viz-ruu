"""Package the verified X archive and interactive timeline in one offline file."""
import base64
import json
from extract import ROOT, check, TAG, PHRASE


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def fonts():
    styles = []
    for slug, family, weights in [('lora', 'Lora', [700]), ('pt-sans', 'PT Sans', [400, 700])]:
        license_text = read(f'design/fonts/{slug}-LICENSE.txt').strip().lstrip('\ufeff')
        styles.append(f'/* {license_text} */')
        for weight in weights:
            font = ROOT / f'design/fonts/{slug}-{weight}.woff2'
            encoded = base64.b64encode(font.read_bytes()).decode('ascii')
            styles.append(f"@font-face {{font-family:'{family}';font-weight:{weight};"
                          f"src:url(data:font/woff2;base64,{encoded}) format('woff2');}}")
    return '\n'.join(styles)


def main():
    data = json.loads(read('data/unggahan.json'))
    check(data['posts'])
    assert data['tag'] == TAG and data['phrase'] == PHRASE and data['date'] == '2026-04-17'
    inline = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    page = read('src/story.html')
    for key, value in [
        ('STYLE', fonts() + '\n' + read('design/tokens.css') + '\n' + read('design/kit.css')),
        ('SCRIPT', read('src/story.js')),
        ('DATA', inline),
    ]:
        token = '<!--' + key + '-->'
        assert page.count(token) == 1
        page = page.replace(token, value)
    dest = ROOT / 'index.html'
    dest.write_text(page, encoding='utf-8', newline='\n')
    print(f'{dest.name}: {dest.stat().st_size:,} bytes, {len(data["posts"])} posts, no remote dependencies.')


if __name__ == '__main__':
    main()
