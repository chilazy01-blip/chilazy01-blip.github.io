#!/usr/bin/env python3
"""Verify the current report and coexistence with both historical reports."""
from pathlib import Path
import asyncio
import json
import os
import re
import pymupdf
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'checks/foundation'
OUT.mkdir(exist_ok=True)
B = json.loads((ROOT / 'content/briefings/2026-12-04.json').read_text())
C = json.loads((ROOT / 'content/foundation-assets/foundation-catalog-20261204.json').read_text())
BASE = os.environ.get('MESH_SITE_URL', 'http://127.0.0.1:8766/')

async def main():
    result = {'errors': [], 'fit': [], 'downloads': [], 'print': {}, 'viewports': []}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        for label, width, height in [('desktop', 1440, 900), ('projector', 1366, 768), ('mobile', 390, 844)]:
            page = await browser.new_page(viewport={'width': width, 'height': height})
            page.on('pageerror', lambda e: result['errors'].append(str(e)))
            await page.goto(BASE + '#report/2026-12-04/overview', wait_until='load')
            await page.locator('[data-brief-slide="overview"]').wait_for()
            assert await page.locator('.briefing-nav a').count() == len(B['slides'])
            assert await page.locator('.report-switch a').count() == 4
            assert '27 组公共数据' in await page.locator('.foundation-catalog-links').inner_text()
            assert await page.evaluate('''() => [...document.querySelectorAll('.foundation-catalog-links a')].every(a=>a.getBoundingClientRect().bottom<=innerHeight)'''), (label,'Full catalog links are below first screen')
            await page.locator('.foundation-speaker-notes summary').click()
            assert await page.locator('.foundation-speaker-notes p').count() >= 2
            if label == 'desktop':
                for item in B['downloads']:
                    response = await page.request.get(BASE + item['url'])
                    assert response.ok, (item, response.status)
                    result['downloads'].append({'url': item['url'], 'status': response.status, 'bytes': len(await response.body())})
            await page.locator('#present-action').click()
            for i, s in enumerate(B['slides']):
                if i:
                    await page.keyboard.press('ArrowRight')
                    await page.wait_for_function('(id)=>document.querySelector("[data-brief-slide]").dataset.briefSlide===id', arg=s['id'])
                assert f'{i+1} / {len(B["slides"])}' in await page.locator('#slide-position').inner_text()
                assert s['takeaway'] in await page.locator('.brief-takeaway').inner_text()
                assert '分钟' not in await page.locator('.briefing-meta').inner_text()
                assert not await page.locator('.report-switch').is_visible()
                assert not await page.locator('.foundation-speaker-notes').is_visible()
                if s.get('rows'):
                    assert await page.locator('.foundation-interface-table tbody tr').count() == len(s['rows'])
                if s.get('dataHandoffs'):
                    assert await page.locator('.foundation-data-handoffs>section').count() == 2
                    assert s['dataExample']['text'] in await page.locator('.foundation-data-example').inner_text()
                if s.get('apiSummary'):
                    assert await page.locator('.foundation-api-summary').is_visible()
                    assert await page.locator('.foundation-api-summary tbody tr').count()==5
                    summary_text=await page.locator('.foundation-api-summary').inner_text()
                    assert all(r['detail'] in summary_text for r in s['apiSummary'])
                    assert await page.locator('.foundation-api-example').count()==0
                if s.get('organization'):
                    assert not await page.locator('.foundation-extra').is_visible()
                if s['id'] in ['cgal','geogram','occt','smlib']:
                    assert await page.locator('.foundation-meaning-grid').is_visible()
                    meaning=await page.locator('.foundation-meaning-grid').inner_text()
                    assert '词语说明' in meaning and '用于我们哪里' in meaning
                    assert s['meanings'][0][1] in meaning
                    assert s['implication'] in await page.locator('.foundation-impact').inner_text()
                    assert not re.search(r'\bD\d\d\b',await page.locator('.foundation-impact').inner_text())
                if s.get('apiExample'):
                    assert await page.locator('.foundation-api-example').is_visible()
                    assert await page.locator('.foundation-api-flow>section').count()==4
                    assert 'project_on_face' in await page.locator('.foundation-api-example pre').inner_text()
                    flow_text=await page.locator('.foundation-api-flow').inner_text()
                    assert all(term in flow_text for term in ['输入','后端调用','输出','谁来使用'])
                if s.get('pipeline'):
                    assert await page.locator('.foundation-pipeline li').count() == 4
                await page.evaluate('document.fonts.ready')
                metrics = await page.evaluate('''() => {
                    const box=document.querySelector('.briefing-slide').getBoundingClientRect();
                    const toolbar=document.querySelector('#presentation-toolbar').getBoundingClientRect();
                    const svg=document.querySelector('.foundation-svg-scroll svg');
                    const text=svg?[...svg.querySelectorAll('text')].map(t=>({text:t.textContent,size:parseFloat(getComputedStyle(t).fontSize)*svg.getScreenCTM().d})):[];
                    return {slideBottom:Math.round(box.bottom), toolbarTop:Math.round(toolbar.top), overflow:document.documentElement.scrollWidth>innerWidth+1, minDiagramFont:text.length?Math.min(...text.map(t=>t.size)):null};
                }''')
                assert not metrics['overflow'], (label, s['id'], metrics)
                if label != 'mobile':
                    result['fit'].append({'viewport': label, 'slide': s['id'], **metrics})
                if metrics['minDiagramFont'] is not None:
                    assert metrics['minDiagramFont'] >= 14, (label, s['id'], metrics)
                await page.screenshot(path=str(OUT / f'{label}-{s["id"]}.png'), full_page=(label == 'mobile'))
                await page.locator('[data-brief-evidence]').click()
                assert await page.locator('#evidence-dialog').is_visible()
                assert await page.locator('#evidence-content a').count() == len(s['refs'])
                await page.locator('#close-evidence').click()
            assert await page.locator('#slide-next').is_disabled()
            await page.keyboard.press('ArrowLeft')
            await page.wait_for_url('**/interfaces')
            await page.keyboard.press('Escape')
            assert not await page.locator('#presentation-toolbar').is_visible()
            await page.goto(BASE + '#appendix/2026-12-04')
            await page.locator('.foundation-version-grid').wait_for()
            assert await page.locator('.foundation-version-grid>div').count() == 4
            assert await page.locator('.foundation-catalog-entry-grid a').count() == 2
            await page.goto(BASE+'#report/2026-12-04/cgal')
            await page.locator('.foundation-extra summary').click()
            assert await page.locator('.foundation-org-table tbody tr').count() == 4
            assert 'Surface_mesh' in await page.locator('.foundation-org-table').inner_text()
            await page.goto(BASE+'#catalog/2026-12-04/data')
            await page.locator('.foundation-catalog-card').first.wait_for()
            assert await page.locator('.foundation-catalog-card').count() == 27
            await page.locator('[data-catalog-search]').fill('D17')
            assert await page.locator('.foundation-catalog-card').count() == 1
            await page.locator('#catalog-D17 summary').click()
            assert 'twin/opposite' in await page.locator('#catalog-D17 .catalog-fields').inner_text()
            await page.locator('[data-catalog-search]').fill('no_such_field_123')
            assert await page.locator('.catalog-no-results').count() == 1
            await page.locator('[data-catalog-action="clear"]').click()
            for group,count in [('common',5),('L2',2),('L3',9),('L4',10),('OCT',1)]:
                await page.locator('[data-catalog-group]').select_option(group)
                assert await page.locator('.foundation-catalog-card').count() == count
            await page.goto(BASE+'#catalog/2026-12-04/interfaces')
            await page.locator('.foundation-catalog-card').first.wait_for()
            assert await page.locator('.foundation-catalog-card').count() == 58
            assert await page.locator('.catalog-tabs a[href$="/interface-summary"]').count()==1
            await page.locator('[data-catalog-search]').fill('project_on_face')
            assert await page.locator('.foundation-catalog-card').count() == 1
            await page.locator('.foundation-catalog-card summary').click()
            assert 'ClosestPointBatch' in await page.locator('.catalog-record-body pre').inner_text()
            assert await page.locator('.catalog-definition-list>div').count() == 7
            await page.locator('[data-catalog-action="clear"]').click()
            await page.locator('[data-catalog-priority]').select_option('C')
            assert await page.locator('.foundation-catalog-card').count() == 2
            await page.locator('[data-catalog-action="open"]').click()
            assert await page.locator('.foundation-catalog-card[open]').count() == 2
            await page.locator('[data-catalog-action="close"]').click()
            assert await page.locator('.foundation-catalog-card[open]').count() == 0
            await page.goto(BASE+'#catalog/2026-12-04/interfaces/L3-09')
            await page.locator('#catalog-L3-09[open]').wait_for()
            assert await page.locator('.foundation-catalog-card').count() == 58
            await page.locator('#catalog-L3-09 a[href$="/data/D09"]').click()
            await page.locator('#catalog-D09[open]').wait_for()
            assert await page.locator('.foundation-catalog-card').count() == 27
            assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            await page.screenshot(path=str(OUT/f'{label}-catalog-D09.png'),full_page=False)
            await page.goto(BASE + '#reports')
            await page.locator('.archive-card').first.wait_for()
            assert await page.locator('.archive-card').count() == 4
            await page.goto(BASE + '#report/2026-12-01/overview')
            await page.locator('[data-brief-slide="overview"]').wait_for()
            assert await page.locator('.briefing-nav a').count() == 7
            await page.goto(BASE + '#report/2026-11-28/overview')
            await page.locator('.hero').wait_for()
            assert await page.locator('.work-card').count() == 5
            if label == 'desktop':
                for report_id, first, count in [('2026-12-04', 'overview', len(B['slides'])), ('2026-12-01', 'overview', 7), ('2026-11-28', 'overview', 8)]:
                    await page.goto(BASE + f'#report/{report_id}/{first}')
                    await page.wait_for_function('(id)=>window.MeshBriefing.data.id===id', arg=report_id if report_id != '2026-11-28' else '2026-12-01')
                    path = OUT / f'print-{report_id}.pdf'
                    await page.pdf(path=str(path), print_background=True, prefer_css_page_size=True)
                    pdf = pymupdf.open(path)
                    result['print'][report_id] = len(pdf)
                    assert len(pdf) == count, ('print page count', report_id, len(pdf))
                    assert all(len(p.get_text()) > 150 for p in pdf), ('empty print page', report_id)
                await page.goto(BASE + '#sources')
                await page.locator('.foundation-all-sources summary').click()
                assert await page.locator('.foundation-all-sources a').count() == await page.evaluate('window.MeshBriefing.data.sources.length')
                pdf=pymupdf.open(ROOT/'dist/downloads/foundation-research-20261204.pdf')
                assert len(pdf)==81
                assert not any(l.get('kind') in [pymupdf.LINK_LAUNCH,pymupdf.LINK_GOTOR] for p in pdf for l in p.get_links())
                assert not any('/data1/' in str(l) or 'file://' in str(l) for p in pdf for l in p.get_links())
            result['viewports'].append(label)
            await page.close()
        offline = await browser.new_page()
        await offline.route('https://**/*', lambda route: route.abort())
        await offline.route('http://**/*', lambda route: route.abort())
        await offline.goto((ROOT/'dist/index.html').as_uri()+'#report/2026-12-04/cgal')
        await offline.locator('[data-brief-slide="cgal"]').wait_for()
        assert await offline.locator('.foundation-svg-scroll svg').count() == 1
        await offline.goto((ROOT/'dist/index.html').as_uri()+'#catalog/2026-12-04/interfaces/L2-05')
        await offline.locator('#catalog-L2-05[open]').wait_for()
        assert 'intersect_triangles' in await offline.locator('#catalog-L2-05 summary').inner_text()
        result['offline'] = True
        await browser.close()
    (OUT/'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    assert not result['errors'], result['errors']
    misses = [m for m in result['fit'] if m['slideBottom'] > m['toolbarTop']-5]
    assert not misses, ('presentation toolbar overlap', misses)
    print(json.dumps(result, ensure_ascii=False))

asyncio.run(main())
