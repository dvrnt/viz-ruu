"""Reconcile the newsroom workbook with the original profile captures, offline."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent
TAG = '#DialogRUUKetenagakerjaan'
PHRASE = 'DPR Rangkul Pengusaha dan Pekerja'
SEED = '2044973256005022087'
COMBO = TAG + ' ' + PHRASE
WIB = timezone(timedelta(hours=7))
REFERENCE = datetime(2026, 4, 17, 9, 56, 32, tzinfo=WIB)


def extract():
    wb = load_workbook(SOURCE / 'coordination_review/X_Prompt.xlsx')
    sheet = wb['All 144 posts']
    out = []
    for cells in list(sheet.rows)[1:]:
        label, offset, handle, local_time, _, text, pid, path, idx, _ = (c.value for c in cells)
        assert isinstance(pid, str) and pid.isdigit()
        archive = SOURCE / 'profil_twitter_json' / (handle + '.json')
        assert path.replace(chr(92), '/') == archive.relative_to(SOURCE).as_posix()
        capture = json.loads(archive.read_text(encoding='utf-8'))
        post = capture['posts'][idx]
        when = datetime.fromisoformat(post['created_at']).astimezone(WIB)
        url = cells[4].hyperlink.target
        username = urlsplit(url).path.split('/')[1]
        assert url == post['tweet_url'] == f'https://x.com/{username}/status/{pid}'
        assert username.casefold() == handle == post['screen_name'].casefold()
        assert pid == post['tweet_id'] and text == post['tweet_text']
        assert local_time == when.strftime('%Y-%m-%d %H:%M:%S')
        assert offset == (when - REFERENCE).total_seconds()
        assert text.casefold().count(TAG.casefold()) == 1
        if pid == SEED:
            assert text == 'tambahkan  ' + COMBO + ' dalam narasi'
            assert handle == 'ayanahumairah' and offset == 0
            kind = 'Instruction'
        elif re.search(r'\b' + PHRASE + r'\b', text):
            kind = 'Exact phrase'
        elif re.search(r'\b' + PHRASE + r'\b', text, re.I):
            kind = 'Case variant'
        else:
            kind = 'Tag only'
        assert label == kind
        # Preserve capitalization of the original URL, not Excel's lookup key.
        out.append(dict(id=pid, handle=username, time=local_time[11:], delta=offset,
                        url=url, text=text, category=kind))
    wb.close()
    out.sort(key=lambda p: (p['delta'], p['id']))
    check(out)
    return dict(date='2026-04-17', timezone='Asia/Jakarta', tag=TAG, phrase=PHRASE, posts=out)


def check(rows):
    assert len(rows) == len({p['id'] for p in rows}) == 144
    assert len({p['handle'].casefold() for p in rows}) == 142
    assert Counter(p['category'] for p in rows) == {
        'Exact phrase': 135, 'Case variant': 2, 'Instruction': 1, 'Tag only': 6}
    before = [p for p in rows if p['delta'] < 0]
    after = [p for p in rows if p['delta'] > 0]
    assert len(before) == 37 and len(after) == 106
    names = lambda ps: {p['handle'].casefold() for p in ps}
    matching = [p for p in after if p['category'] in ('Exact phrase', 'Case variant')]
    assert len(names(before)) == 37 and len(names(after)) == 104
    assert len(matching) == 100 and len(names(matching)) == 98
    assert names(before).isdisjoint(names(matching))
    assert len(names([p for p in matching if p['delta'] <= 92])) == 18
    assert len(names(before + matching)) == 135
    assert len(names(rows[:6])) == 6
    assert len(names([p for p in after if p['text'].endswith(COMBO)])) == 60
    assert all(p['category'] == 'Exact phrase' for p in before)
    assert [p['delta'] for p in rows[:7]] == [-92] * 6 + [-89]
    assert [p['delta'] for p in after[:3]] == [7, 8, 8] and after[-1]['time'] == '11:40:50'
    assert len(names(after[:3])) == 3 and all(p['text'].endswith(COMBO) for p in after[:3])
    assert all('sepakat bedah bersama RUU ketenagakerjaan' in after[i]['text'] for i in (0, 2))
    assert all(p['time'] == '09:55:00' for p in rows[:6])
    assert [sum(p['delta'] <= n for p in after) for n in (92, 300, 600, 900, 1800)] == [18, 44, 68, 85, 96]
    assert [sum(p['text'].endswith(COMBO) for p in group) for group in (before, after)] == [16, 62]
    assert sum('sepakat bedah bersama ruu ketenagakerjaan' in p['text'].casefold() for p in after) == 7
    assert sum(p['handle'].casefold() == 'ayanahumairah' for p in rows) == 1
    assert Counter(Counter(p['text'] for p in rows).values()) == {1: 136, 2: 4}
    assert len({p['text'] for p in after}) == 104
    pair = [p for p in rows if p['delta'] in (336, 451)]
    assert len(pair) == 2 and pair[0]['text'] == pair[1]['text']
    assert pair[0]['handle'] != pair[1]['handle']


if __name__ == '__main__':
    data = extract()
    (ROOT / 'data/unggahan.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Verified 144 posts, 142 profiles, text, URLs, timestamps, categories and editorial counts.')
