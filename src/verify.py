"""Acceptance checks for the offline chronology. Run python -B src/verify.py."""
from collections import Counter
import json
import re
import struct
import xml.etree.ElementTree as ET
from playwright.sync_api import expect, sync_playwright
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
    for a,b in [('ink','paper'), ('ink','marker'),('ink','peach'), ('tag','peach'),('muted','paper'),('muted','peach'),
                ('orange','peach'),('blue','white'),('action','white'),('edge','paper'),('line-shade','chart-marker'),
                ('muted','chart-marker'),('orange','chart-marker'),('blue','chart-marker')]:
        ratio=luminance(b)/luminance(a)
        assert ratio >= (3 if a in ('edge','line-shade') else 4.5), (a,b,ratio)


def check_selection(page, group, count):
    assert re.match(rf'^{count}\b', page.locator('#postCount').text_content())
    picked = page.locator('#pickedPosts')
    entries = picked.locator('.entry[data-id]')
    assert entries.evaluate_all('es => es.map(e => e.dataset.id)') == [p['id'] for p in group]
    assert picked.locator('.words').all_text_contents() == [p['text'] for p in group]
    assert picked.locator('details[open]').count() == 0
    assert picked.locator('details .entry').count() == len(group)-1
    assert picked.locator('.words:visible').all_text_contents() == [group[0]['text']]


def check_seconds(page, posts):
    # Read hidden quotes too. Repeated accounts and the prompt each contribute a post.
    actual = page.evaluate('''() => {
        const graph = document.querySelector('#graphArea');
        const key = key => graph.dispatchEvent(new KeyboardEvent('keydown', {key}));
        key('Home');
        const rows = [];
        for (let i=0; i<Number(graph.getAttribute('aria-valuemax')); i++) {
            rows.push([document.querySelector('#clock').textContent,
                       parseInt(document.querySelector('#postCount').textContent),
                       [...document.querySelectorAll('#pickedPosts .entry')].map(e =>
                           [e.dataset.id, e.querySelector('.words').textContent])]);
            key('ArrowRight');
        }
        return rows;
    }''')
    expected = []
    count = 0
    for t in sorted({p['time'] for p in posts}):
        group = [[p['id'], p['text']] for p in posts if p['time']==t]
        count += len(group)
        expected.append([t+' WIB', count, group])
    assert len(actual) == len(expected) == 125
    assert actual == expected


def browser_checks(page, data):
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(4000)
    assert json.loads(page.locator('#archive').text_content()) == data
    posts = data['posts']
    assert page.locator('h1').inner_text() == page.title() == 'Dari Prompt ke Lonjakan Tagar'
    assert page.locator('.mast, .lead, #download, [download]').count() == 0
    assert 'data:image/png;base64,' not in page.content()
    sheet = page.locator('main.sheet')
    assert sheet.count() == 1 and sheet.locator(':scope > header:first-child > h1:first-child').count() == 1
    assert sheet.evaluate('s => getComputedStyle(s).backgroundColor') == 'rgb(255, 255, 255)'
    assert page.locator('details[open]').count() == 0
    ranges = page.locator('select#range')
    assert ranges.input_value() == 'all'
    assert ranges.locator('option:checked').inner_text() == 'Keseluruhan'
    assert page.locator('#playback').get_attribute('aria-label') == 'Putar kronologi'
    assert page.evaluate('''async () => {
        await document.fonts.ready;
        return document.fonts.size === 3 && [...document.fonts].every(f => f.status === 'loaded') &&
            getComputedStyle(document.querySelector('h1')).fontFamily.includes('Lora') &&
            getComputedStyle(document.querySelector('.words')).fontFamily.includes('PT Sans');
    }''')
    assert ranges.locator('option').evaluate_all('os => os.map(o => o.value)') == ['all', 'short']
    graph = page.locator('#graphArea')
    clock = page.locator('#clock')
    assert clock.text_content() == '09:56:32 WIB'
    check_selection(page, posts[37:38], 38)
    assert graph.locator('.seed-dot').count() > 0
    labels = ' '.join(graph.locator('text').all_text_contents())
    for pattern in (r'09:56:32', r'\b37\b', r'\+68.*10\s+menit', r'\b144\b'):
        assert re.search(pattern, labels, re.S), labels
    minutes = Counter(p['time'][:5] for p in posts)
    offsets = sorted(int(t[:2])*60+int(t[3:])-(9*60+55) for t in minutes)
    bars = graph.locator('.bar[data-minute]')
    assert sorted(bars.evaluate_all('bs => bs.map(b => Number(b.dataset.minute))')) == offsets
    graph.locator('.stamp.rise').click()
    ten_minutes = [p for p in posts if p['delta'] <= 600]
    check_selection(page, ten_minutes[-1:], len(ten_minutes))
    graph.locator('.seed-text').click()
    check_selection(page, posts[37:38], 38)

    log = page.locator('details#log')
    summary = log.locator('summary')
    assert '144 unggahan' in summary.locator('#total').text_content()
    assert not page.locator('#records').is_visible()
    summary.press('Enter')
    expect(page.locator('#records tr')).to_have_count(144)
    assert page.locator('#records').is_visible()
    result = page.locator('#records tr').evaluate_all('''rs => rs.map(r => [
        r.dataset.id, r.querySelector('time').textContent, r.querySelector('.words').textContent,
        r.querySelector('a').href, r.querySelector('a').textContent.trim()])''')
    assert result == [[p['id'],p['time'],p['text'],p['url'],'@'+p['handle']] for p in posts]
    assert page.locator('#records .words .hash').count() == 144
    assert page.locator('#records .words:not(:has(mark))').count() == 6
    page.check('#matches')
    assert page.locator('#records tr').count() == 137
    assert '137 unggahan dari 135 akun' in page.locator('#accountCount').text_content()
    assert bars.count() == len(minutes)
    check_selection(page, posts[37:38], 38)
    log.locator('#first').press('Enter')
    assert clock.text_content() == '09:55:00 WIB'
    check_selection(page, posts[:6], 6)
    extra = page.locator('#pickedPosts details > summary')
    extra.press('Enter')
    assert page.locator('#pickedPosts .words:visible').count() == 6
    extra.press('Enter')
    assert log.locator('#seed').is_disabled()
    page.uncheck('#matches')
    assert page.locator('#records tr').count() == 144
    log.locator('#seed').press('Space')
    check_selection(page, posts[37:38], 38)
    summary.click()
    graph.press('ArrowRight')
    check_selection(page, posts[38:39], 39)
    page.locator('#timeNext').press('Enter')
    check_selection(page, posts[39:41], 41)
    page.click('#timePrev')
    check_selection(page, posts[38:39], 39)
    page.click('#playback')
    clock.filter(has_text='09:56:40 WIB').wait_for()
    page.click('#playback')
    assert page.locator('#playback').get_attribute('aria-label') == 'Putar kronologi'
    graph.press('End')
    assert clock.text_content() == '11:40:50 WIB'
    assert page.locator('#timeNext').is_disabled()
    check_seconds(page, posts)
    for i,n in [(0,32),(1,13),(2,11),(105,1)]:
        graph.locator(f'.bar[data-minute="{i}"]').click(force=True)
        minute = divmod(9*60+55+i, 60)
        prefix = '%02d:%02d' % minute
        assert clock.text_content().startswith(prefix) and minutes[prefix] == n
        check_selection(page, [p for p in posts if p['time'].startswith(prefix)],
                        sum(p['time'][:5] <= prefix for p in posts))
    ranges.select_option('short')
    assert graph.locator('.dot[data-delta]').count() == 55
    assert graph.locator('.seed-dot').count() > 0
    graph.press('End')
    assert re.match(r'^56\b', page.locator('#postCount').text_content())
    graph.locator('.dot[data-delta="7"]').click(force=True)
    assert clock.text_content() == '09:56:39 WIB'
    check_selection(page, posts[38:39], 39)
    summary.click()
    expect(page.locator('#records tr')).to_have_count(56)
    page.check('#matches')
    assert page.locator('#records tr').count() == 55
    assert graph.locator('.dot[data-delta]').count() == 55
    page.uncheck('#matches')
    summary.click()
    assert page.locator('details[open]').count() == 0
    print('Archive: 144 posts, 125 active seconds, playback, filters, minutes and short view passed.')


def layouts(page):
    for w in (320,360,390,430,570,640,768,820,850,980,1024,1280,1440):
        page.set_viewport_size({'width':w,'height':890})
        for mode in ('short','all'):
            page.select_option('#range', mode)
            assert page.locator('details[open]').count() == 0
            assert page.locator('#pickedPosts .words:visible').count() == 1
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth'), (w,mode)
            result=page.evaluate('''() => {
                const area=document.querySelector('#graphArea').getBoundingClientRect();
                const labels=[...document.querySelectorAll('#graphArea text')].map(t=>t.getBoundingClientRect());
                const points=[...document.querySelectorAll('#graphArea .dot, #graphArea .bar, #graphArea .seed-dot')].map(p=>p.getBoundingClientRect());
                const intersect=(a,b)=> a.left<b.right && a.right>b.left && a.top<b.bottom && a.bottom>b.top;
                const fits=labels.length>0 && points.length>0 && [...labels,...points].every(b=>b.left>=area.left-1 && b.right<=area.right+1 && b.top>=area.top-1 && b.bottom<=area.bottom+1);
                const hits=points.some(p=>labels.some(l=>intersect(p,l))) ||
                    labels.some((a,i)=>labels.slice(i+1).some(b=>intersect(a,b)));
                const buttons=[...document.querySelectorAll('button,select,summary,.filter')].filter(b=>b.offsetParent);
                const clipped=[...document.querySelectorAll('.heading,.toolbar,#reading,#pickedPosts,.words,summary')]
                    .filter(e=>e.offsetWidth && (e.scrollWidth>e.clientWidth+1 || e.scrollHeight>e.clientHeight+1));
                return [fits,hits,buttons.filter(b=>b.offsetHeight<44||b.offsetWidth<44).map(b=>b.id||b.tagName),
                        clipped.map(e=>e.id||e.className||e.tagName)];
            }''')
            assert result==[True,False,[],[]], (w,mode,result)
        page.click('#log > summary')
        assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
        assert page.locator('#log button, #log .filter').evaluate_all(
            'els => els.every(e => e.offsetWidth >= 44 && e.offsetHeight >= 44)'), w
        page.click('#log > summary')
    page.emulate_media(forced_colors='active')
    page.click('#log > summary')
    page.locator('#log #following').press('Enter')
    page.click('#log > summary')
    assert page.locator('#clock').text_content() == '09:56:39 WIB'
    assert re.match(r'^39\b', page.locator('#postCount').text_content())
    page.locator('.notes > summary').press('Enter')
    assert page.locator('.notes[open]').count() == 1
    print('Layout: 13 widths, both ranges, touch controls, forced colors, and chart bounds passed.')


def phone_checks(browser):
    page = browser.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                            device_scale_factor=2, color_scheme='light', offline=True)
    page.goto((ROOT/'index.html').as_uri())
    assert page.evaluate('''() => innerWidth === 390 && scrollY === 0 &&
        document.querySelector('#pickedPosts .words').getBoundingClientRect().bottom <= innerHeight''')
    button = page.locator('#playback')
    assert button.get_attribute('aria-label') == 'Jeda kronologi'
    expect(page.locator('#clock')).to_have_text('09:56:39 WIB', timeout=6000)
    expect(page.locator('#clock')).to_have_text('09:56:40 WIB', timeout=3000)
    button.tap()
    assert button.get_attribute('aria-label') == 'Putar kronologi'
    button.tap()
    page.tap('#graphArea .stamp.rise')
    assert button.get_attribute('aria-label') == 'Putar kronologi'
    assert page.locator('#postCount').inner_text() == '106 dari 144 unggahan'
    page.tap('#graphArea .seed-text')
    assert page.locator('#clock').inner_text() == '09:56:32 WIB'
    page.tap('#timeNext')
    assert page.locator('#clock').inner_text() == '09:56:39 WIB'
    page.tap('#log > summary')
    expect(page.locator('#records tr')).to_have_count(144)
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
    page.close()
    print('Phone: prompt visible at launch, milestone taps, navigation and archive passed.')


if __name__=='__main__':
    data=extract()
    check_poster(data['posts'])
    check_kit()
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        # The graphic is a single light print palette, even if the host OS changes theme.
        page=browser.new_page(color_scheme='light',offline=True,reduced_motion='reduce',timezone_id='America/New_York')
        errors=[]
        page.on('pageerror',lambda exc: errors.append(str(exc)))
        page.on('request',lambda req: errors.append(req.url) if req.url.startswith('http') else None)
        browser_checks(page,data)
        layouts(page)
        phone_checks(browser)
        assert not errors, errors
        browser.close()
    print('PASS: offline chronology and print editions.')
