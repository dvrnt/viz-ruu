"""Acceptance checks for the offline chronology. Run python -B src/verify.py."""
import base64
from collections import Counter
import json
import re
import struct
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
from extract import ROOT, extract


def check_poster(posts):
    image = (ROOT / 'infografik.png').read_bytes()
    assert struct.unpack('>II', image[16:24]) == (2160, 2700)
    assert len(re.findall(rb'/Type\s*/Page\b', (ROOT / 'infografik.pdf').read_bytes())) == 1
    svg = ET.parse(ROOT / 'infografik.svg').getroot()
    points = svg.findall('.//*[@id="timeline"]/{*}g')
    expected = [p for p in posts if abs(p['delta']) <= 92 and p['delta']]
    assert len(points) == len(expected) == 55
    for point, p in zip(points, expected):
        assert point.find('{*}title').text == p['time'] + ' @' + p['handle']
        assert float(point.find('{*}circle').get('cx')) == 540+5*p['delta']
    for p in posts[37:39]:
        group = svg.find('.//*[@id="post-' + p['id'] + '"]')
        assert ''.join(''.join(e.itertext()) for e in group.findall('{*}text')) == p['text']
    print('Poster: 55 positions, two quotes, PNG dimensions, PDF pages verified.')
    return image


def check_kit():
    css = (ROOT/'design/kit.css').read_text(encoding='utf8')
    tokens = dict(re.findall(r'--([\w-]+):\s*([^;]+);', (ROOT/'design/tokens.css').read_text(encoding='utf8')))
    assert set('ink paper white blue orange marker title body tight plain bold s m corner soft shadow raised near above duration ease touch icon icon-weight'.split()) <= set(tokens)
    assert not re.search(r'#[0-9a-f]{3,8}\b|\brgba?\(|\bhsla?\(', css, re.I)
    assert set(re.findall(r'var\(--([\w-]+)\)',css)) <= set(tokens)
    def luminance(name):
        rgb = [v/255 for v in bytes.fromhex(tokens[name][1:])]
        vals = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
        return sum(c*l for c,l in zip(vals,(.2126,.7152,.0722)))+.05
    for a,b in [('ink','paper'), ('ink','marker'),('ink','peach'), ('tag','peach'),('muted','paper'),('muted','peach'),('orange','peach'),('blue','white'),('action','white'),('edge','paper'),('line-shade','chart-marker')]:
        ratio=luminance(b)/luminance(a)
        assert ratio >= (3 if a in ('edge','line-shade') else 4.5), (a,b,ratio)


def browser_checks(page, data, image):
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(4000)
    assert json.loads(page.locator('#archive').text_content()) == data
    posts = data['posts']
    assert base64.b64decode(page.locator('#download').get_attribute('href').split(',')[1]) == image
    assert page.locator('h1').inner_text() == 'Satu frasa, 135 akun'
    assert page.locator('.dot').count()==55
    assert page.locator('#graphArea .seed-dot').count()==2
    with page.expect_download() as saved:
        page.locator('#download').click()
    assert saved.value.path().read_bytes() == image
    assert page.locator('#clock').inner_text()=='09:56:32 WIB'
    assert page.locator('#pickedPosts .words').all_text_contents() == [p['text'] for p in posts[37:42]]
    assert '37 akun' in page.locator('#accountCount').inner_text()
    page.click('#first')
    assert page.locator('.moment').first.locator('article').count()==6
    assert page.locator('#clock').inner_text()=='09:55:00 WIB'
    assert '6 akun' in page.locator('#accountCount').inner_text()
    page.click('#seed')
    page.locator('#graphArea').press('ArrowRight')
    assert page.locator('#pickedPosts article').first.get_attribute('data-id')==posts[38]['id']
    assert '38 akun' in page.locator('#accountCount').inner_text()
    page.click('#timeNext')
    assert page.locator('.moment').first.locator('article').count()==2
    assert '40 akun' in page.locator('#accountCount').inner_text()
    page.click('#more')
    assert page.locator('.moment').count()==9
    page.click('#timePrev')
    page.click('#playback')
    page.locator('#clock').filter(has_text='09:56:40 WIB').wait_for()
    page.click('#playback')
    assert page.locator('#playback').get_attribute('aria-label')=='Putar kronologi'
    page.click('#all')
    assert '144 unggahan dari 142 akun' in page.locator('#total').inner_text()
    page.locator('#graphArea').press('End')
    assert '135 akun' in page.locator('#accountCount').inner_text()
    assert page.locator('#clock').inner_text()=='11:40:50 WIB'
    assert page.locator('#timeNext').is_disabled()
    page.click('#swap')
    result=page.locator('#records tr').evaluate_all('''rs=>rs.map(r=>[r.dataset.id,r.querySelector('time').innerText,r.querySelector('.words').textContent,r.querySelector('a').href,r.querySelector('a').innerText.trim()])''')
    assert result==[[p['id'],p['time'],p['text'],p['url'],'@'+p['handle']] for p in posts]
    assert page.locator('#records .words .hash').count()==144
    assert page.locator('#records .words:not(:has(mark))').count()==6
    page.check('#matches')
    assert page.locator('#records tr').count()==137
    assert '137 unggahan dari 135 akun' in page.locator('#total').inner_text()
    assert page.locator('#seed').is_disabled()
    assert page.locator('.seed-path').count()==1
    page.click('#short')
    assert page.locator('#records tr').count()==55
    page.uncheck('#matches')
    assert page.locator('#records tr').count()==56
    page.click('#all')
    assert page.locator('#records tr').count()==144
    page.click('#swap')
    page.click('#seed')
    # Check every second, including repeats and hashtag-only posts, using keyboard navigation.
    actual=page.evaluate('''() => { const g=document.getElementById('graphArea'); const key=k=>g.dispatchEvent(new KeyboardEvent('keydown',{key:k})); key('Home'); const a=[]; for(let i=0;i<Number(g.getAttribute('aria-valuemax'));i++) {a.push([document.getElementById('clock').textContent.slice(0,8),parseInt(document.getElementById('accountCount').textContent),[...document.querySelectorAll('.moment:first-child article')].map(e=>e.dataset.id)]);key('ArrowRight')}return a;}''')
    expected=[]
    names=set()
    for t in sorted({p['time'] for p in posts}):
        group=[p for p in posts if p['time']==t]
        names.update(p['handle'].lower() for p in group if p['category'] in ['Exact phrase','Case variant'])
        expected.append([t,len(names),[p['id'] for p in group]])
    assert actual == expected
    assert len(actual)==125
    # X coordinates use local clock minute boundaries, not offsets from 09:56:32.
    minutes=Counter(p['time'][:5] for p in posts)
    for i,n in [(0,32),(1,13),(2,11),(105,1)]:
        bar=page.locator(f'.bar[data-minute="{i}"]')
        assert bar.count()==1
        bar.click(force=True)
        assert page.locator('.entry').count()==n, (i,page.locator('#atMinute').inner_text())
        assert minutes[page.locator('#clock').inner_text()[:5]]==n
    page.click('#short')
    page.locator('.dot[data-delta="7"]').click(force=True)
    assert page.locator('#clock').inner_text()=='09:56:39 WIB'
    page.click('#seed')
    page.click('summary')
    assert page.locator('details').get_attribute('open') is not None
    print('Archive: verified all 144 texts, URLs, handles and times. Keyboard: 125 active seconds. Playback, filters, links, minute selections and short view passed.')


def layouts(page):
    for w in (320,360,390,430,570,640,768,820,850,980,1024,1280,1440):
        page.set_viewport_size({'width':w,'height':890})
        for mode in ('short','all'):
            page.click('#'+mode)
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth'), (w,mode)
            result=page.evaluate('''() => {
                const area=document.querySelector('#graphArea').getBoundingClientRect();
                const labels=[...document.querySelectorAll('#graphArea text')].map(t=>t.getBoundingClientRect());
                const points=[...document.querySelectorAll('#graphArea .dot')].map(p=>p.getBoundingClientRect());
                const intersect=(a,b)=> a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top;
                const fits=labels.every(b=>b.left>=area.left-1 && b.right<=area.right+1 && b.top>=area.top && b.bottom<=area.bottom);
                const hits=points.some(p=>labels.some(l=>intersect(p,l)));
                const buttons=[...document.querySelectorAll('button:not([hidden]),.download,.filter')].filter(b=>b.offsetParent);
                return [fits,hits,buttons.filter(b=>b.offsetHeight<44||b.offsetWidth<44).map(b=>b.id)];
            }''')
            assert result==[True,False,[]], (w,mode,result)
        page.click('#swap')
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        page.click('#swap')
    page.emulate_media(forced_colors='active')
    page.click('#following')
    assert '38 akun' in page.locator('#accountCount').inner_text()
    print('Layout: 13 widths, both ranges, touch controls, forced colors, and chart bounds passed.')


if __name__=='__main__':
    data=extract()
    image=check_poster(data['posts'])
    check_kit()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        # The graphic is a single light print palette, even if the host OS changes theme.
        page=browser.new_page(color_scheme='light',offline=True,reduced_motion='reduce',timezone_id='America/New_York')
        errors=[]
        page.on('pageerror',lambda exc: errors.append(str(exc)))
        page.on('request',lambda req: errors.append(req.url) if req.url.startswith('http') else None)
        browser_checks(page,data,image)
        layouts(page)
        assert not errors, errors
        browser.close()
    print('PASS: offline chronology and print editions.')
