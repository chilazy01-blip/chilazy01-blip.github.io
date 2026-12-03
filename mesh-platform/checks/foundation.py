#!/usr/bin/env python3
"""Verify the current report and coexistence with both historical reports."""
from pathlib import Path
import asyncio
import json
import os
import pymupdf
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'checks/foundation'
OUT.mkdir(exist_ok=True)
B = json.loads((ROOT / 'content/briefings/2026-12-04.json').read_text())
BASE = os.environ.get('MESH_SITE_URL', 'http://127.0.0.1:8766/')

async def main():
    result = {'errors': [], 'fit': [], 'downloads': [], 'print': {}, 'viewports': []}
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        for label, width, height in [('desktop', 1440, 900), ('projector', 1366, 768), ('mobile', 390, 844)]:
            page = await browser.new_page(viewport={'width': width, 'height': height})
            page.on('pageerror', lambda e: result['errors'].append(str(e)))
            await page.goto(BASE, wait_until='load')
            await page.locator('[data-brief-slide="cgal"]').wait_for()
            assert await page.locator('.briefing-nav a').count() == 8
            assert await page.locator('.report-switch a').count() == 3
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
                assert f'{i+1} / 8' in await page.locator('#slide-position').inner_text()
                assert s['takeaway'] in await page.locator('.brief-takeaway').inner_text()
                assert '分钟' not in await page.locator('.briefing-meta').inner_text()
                assert not await page.locator('.report-switch').is_visible()
                assert not await page.locator('.foundation-speaker-notes').is_visible()
                if s.get('rows'):
                    assert await page.locator('.foundation-interface-table tbody tr').count() == 5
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
            await page.wait_for_url('**/mesh-interfaces')
            await page.keyboard.press('Escape')
            assert not await page.locator('#presentation-toolbar').is_visible()
            await page.goto(BASE + '#appendix/2026-12-04')
            await page.locator('.foundation-version-grid').wait_for()
            assert await page.locator('.foundation-version-grid>div').count() == 4
            await page.goto(BASE + '#reports')
            await page.locator('.archive-card').first.wait_for()
            assert await page.locator('.archive-card').count() == 3
            await page.goto(BASE + '#report/2026-12-01/overview')
            await page.locator('[data-brief-slide="overview"]').wait_for()
            assert await page.locator('.briefing-nav a').count() == 7
            await page.goto(BASE + '#report/2026-11-28/overview')
            await page.locator('.hero').wait_for()
            assert await page.locator('.work-card').count() == 5
            if label == 'desktop':
                for report_id, first, count in [('2026-12-04', 'cgal', 8), ('2026-12-01', 'overview', 7), ('2026-11-28', 'overview', 8)]:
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
                assert await page.locator('.foundation-all-sources a').count() == len(B['sources'])
            result['viewports'].append(label)
            await page.close()
        offline = await browser.new_page()
        await offline.route('https://**/*', lambda route: route.abort())
        await offline.route('http://**/*', lambda route: route.abort())
        await offline.goto((ROOT/'dist/index.html').as_uri()+'#report/2026-12-04/cgal')
        await offline.locator('[data-brief-slide="cgal"]').wait_for()
        assert await offline.locator('.foundation-svg-scroll svg').count() == 1
        result['offline'] = True
        await browser.close()
    (OUT/'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    assert not result['errors'], result['errors']
    misses = [m for m in result['fit'] if m['slideBottom'] > m['toolbarTop']-5]
    assert not misses, ('presentation toolbar overlap', misses)
    print(json.dumps(result, ensure_ascii=False))

asyncio.run(main())
