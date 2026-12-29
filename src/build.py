"""Package the verified X archive, presentation and downloadable poster in one file."""
import base64
import json
from pathlib import Path
from extract import ROOT, check, TAG, PHRASE


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def main():
    data = json.loads(read('data/unggahan.json'))
    check(data['posts'])
    assert data['tag'] == TAG and data['phrase'] == PHRASE and data['date'] == '2026-04-17'
    inline = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    page = read('src/story.html')
    for key, value in [
        ('STYLE', read('design/tokens.css') + '\n' + read('design/kit.css')),
        ('PNG', base64.b64encode((ROOT / 'infografik.png').read_bytes()).decode()),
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
