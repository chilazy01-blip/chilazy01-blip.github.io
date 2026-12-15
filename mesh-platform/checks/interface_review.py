"""Exercise the 15 December briefing on file://, including the portable HTML, or Pages."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, pymupdf, json
from urllib.parse import urlparse, unquote

root = Path(__file__).resolve().parents[1]
arg = sys.argv[1] if len(sys.argv)>1 else str(root/'dist/index.html')
url = arg if arg.startswith(('https:','http:')) else Path(arg).resolve().as_uri()
book = json.loads((root/'content/briefings/2026-12-15.json').read_text())
route = '#report/2026-12-15/'
def run(browser):
    errors = []
    page = browser.new_page(viewport={'width':1366,'height':820},accept_downloads=True,ignore_https_errors=False)
    page.set_default_timeout(18000 if url.startswith('https:') else 4000)
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: errors.append((r.url[:120], r.failure)) if r.resource_type!='document' else None)
    page.goto(url)
    def view(k):
        page.goto(url + route + k)
        page.wait_for_selector('#main-view .ir[data-brief-slide="'+k+'"]')
    def width_ok():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), page.url
    q = lambda s:page.locator('#main-view '+s)
    q('.ir-hero').wait_for()
    assert '公共接口初版设计' in q('.ir-stats').inner_text()
    assert not q('.ir-questions').count() and '会上优先确认' not in q('.ir').first.inner_text()
    q('[data-model=cad]').click()
    assert '圆柱面' in q('.ir-model figcaption').inner_text()
    q('[data-rotate]').click()
    q('[data-model=mesh]').click()
    assert '106' in q('.ir-model figcaption').inner_text()
    for n,item in enumerate(book['downloads']):
        href = q('.ir-dl a').nth(n).evaluate('a=>a.href')
        if href.startswith('file:'):
            assert Path(unquote(urlparse(href).path)).read_bytes()==(root/'dist'/item['url']).read_bytes()
            continue
        with page.expect_download() as d:
            q('.ir-dl a').nth(n).click()
        target=root/'dist'/item['url']
        assert d.value.suggested_filename==target.name, d.value.suggested_filename
        assert d.value.path().read_bytes()==target.read_bytes(), target
    page.locator('#present-action').click()
    page.keyboard.press('ArrowRight')
    q('[data-brief-slide=l1]').wait_for()
    page.keyboard.press('Escape')
    for s in book['slides'][1:6]:
        view(s['id'])
        width_ok()
        entries=q('.ir-table [data-lookup]')
        assert len(s['items'])==entries.count()
        if s['id']=='l2':
            assert entries.count()==16 and not q('.ir-flag').count()
        if s['id']!='internal':
            assert q('.ir-illustrations figure').count()==2
        for n,item in enumerate(s['items']):
            button=entries.nth(n)
            assert button.get_attribute('data-lookup')==item['id']
            button.evaluate("b=>b.scrollIntoView({block:'center',behavior:'instant'})")
            pos=page.evaluate('scrollY')
            button.click()
            assert q('dialog h2').inner_text()==item['title']
            assert q('dialog .ir-ref a').count()==len(item['refs'])
            if 'contract' in item:
                assert item['contract']['question'] in q('dialog').inner_text()
            q('dialog [data-dismiss]').click()
            assert abs(page.evaluate('scrollY')-pos)<2, (item['id'],pos,page.evaluate('scrollY'))
    q('.ir-nav [data-find]').click()
    q('input[type=search]').fill('L4-08')
    q('dialog [data-lookup=L4-08]').click()
    q('dialog [data-find]').click()
    assert q('input[type=search]').input_value()=='L4-08'
    page.keyboard.press('Escape')
    view('review')
    for i,expected in enumerate([[0,0],[0,3],[1,1]]):
        q(f'[data-case="{i}"]').click()
        assert [int(t[0]) for t in q('.ir-case b').all_inner_texts()]==expected
    assert q('.ir-check').count()==14 and q('.ir-trial').count()==6
    assert q('.ir-talk').count()==7
    assert '与算法层需要进一步明确的调用约定' in q('[data-brief-slide=review]').inner_text()
    q('.ir-check summary').first.click()
    assert q('.ir-check[open]').count()==1
    pdf=pymupdf.open(stream=page.pdf(prefer_css_page_size=True,print_background=True),filetype='pdf')
    pages=[p.get_text() for p in pdf]
    plain=''.join(pages).replace(' ','').replace('\n','')
    assert all(term not in plain for term in ('优先确认','重点确认','建议保留','讨论项'))
    assert all(len(t)>90 for t in pages) and plain.count('交接约定')>=14
    for s in book['slides']:
        for item in s.get('items',[]):
            assert item['id'] in plain and item['title'].replace(' ','') in plain,item['id']
    for k in ('appendix','plan','sources','reports'):
        page.goto(url+'#'+k)
        page.wait_for_timeout(140)
        width_ok()
        assert q('h1').count()
    for date in ('11-28','12-01','12-04','12-08'):
        page.goto(url+'#report/2026-'+date+'/overview')
        page.wait_for_timeout(175)
        assert not q('.ir-hero').count() and q('h1').count()+q('h2').count()>0, (date,page.title())
        page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
        assert page.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)'),date
    for w in [1024,390,350]:
        page.set_viewport_size({'width':w,'height':810})
        for s in book['slides']:
            view(s['id'])
            width_ok()
        view('l4')
        q('.ir-table [data-lookup=L4-08]').click()
        width_ok()
        q('dialog [data-dismiss]').click()
    assert not errors, errors[:4]
    print('PASS',arg,'57 details, 4 downloads, search, presentation, 3 ray positions, 4 archives, 4 widths,',len(pages),'printed pages')
with sync_playwright() as a:
    b=a.chromium.launch(args=['--no-sandbox'])
    run(b)
    b.close()
