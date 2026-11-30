#!/usr/bin/env python3
"""Exercise report navigation, diagrams, comparison, sources and offline use."""
from pathlib import Path
import asyncio
import json
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
BASE = 'http://127.0.0.1:8765/'
HASH = '#report/2026-11-28/'
PROJECTS = ['meshkit', 'smesh', 'gmsh', 'foam', 'mada']

async def main():
    result = {'viewports': [], 'errors': [], 'failed_requests': []}
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        for label, width, height in [('desktop', 1440, 1000), ('mobile', 390, 844)]:
            context = await browser.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
            page = await context.new_page()
            page.on('pageerror', lambda error: result['errors'].append(str(error)))
            page.on('requestfailed', lambda request: result['failed_requests'].append(request.url))
            async def route(hash):
                await page.goto(BASE + hash, wait_until='networkidle')
            async def layout():
                sizes = await page.evaluate('({w: innerWidth, sw: document.documentElement.scrollWidth})')
                assert sizes['sw'] <= sizes['w'] + 1, (label, sizes, page.url)
                ids = await page.locator('[id]').evaluate_all('(nodes) => nodes.map(n => n.id)')
                assert len(ids) == len(set(ids)), (label, 'duplicate IDs')
            async def screenshot(name):
                await page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
                await page.screenshot(path=str(ROOT / 'checks' / (name + '-' + label + '.png')), full_page=True)
            await route(HASH + 'overview')
            assert await page.locator('.work-card').count() == 5
            await page.locator('[data-filter="family"][data-value="agent"]').click()
            assert await page.locator('.work-card').count() == 2
            await page.locator('[data-filter="family"][data-value="all"]').click()
            assert await page.locator('.work-card').count() == 5
            await layout()
            await screenshot('overview')
            for key in PROJECTS:
                await route(HASH + key)
                assert await page.locator('.architecture-svg').count() == 1
                assert await page.locator('.module').count() == 4
                assert await page.locator('.comparison-table tbody tr').count() == 3
                await page.locator('[data-evidence]').click()
                assert await page.locator('#evidence-dialog').is_visible()
                links = await page.locator('.evidence-item').evaluate_all('(nodes) => nodes.map(n => ({href:n.href,rel:n.rel}))')
                assert len(links) == 3
                assert all('/blob/' in link['href'] and 'noopener' in link['rel'] for link in links)
                await page.locator('#close-evidence').click()
                assert not await page.locator('#evidence-dialog').is_visible()
                await layout()
                if key in ('meshkit', 'foam'):
                    await screenshot(key)
            await route(HASH + 'matrix')
            assert await page.locator('#matrix-body tr').count() == 9
            await page.locator('[data-layer="L6"]').click()
            assert 'L6' in await page.locator('#layer-detail').inner_text()
            await page.locator('[data-filter="matrix"][data-value="控制面"]').click()
            assert await page.locator('#matrix-body tr').count() == 2
            await page.locator('[data-filter="matrix"][data-value="all"]').click()
            assert await page.locator('#matrix-body tr').count() == 9
            await layout()
            await screenshot('matrix')
            await route('#plan')
            assert not await page.locator('#report-sidebar').is_visible()
            assert await page.locator('[data-plan-layer]').count() == 9
            await page.locator('.brief-legacy-plan summary').click()
            await page.locator('[data-plan-layer="L8"]').click()
            assert '智能规划' in await page.locator('#blueprint-detail').inner_text()
            assert await page.locator('.phase').count() == 8
            assert await page.locator('.phase .tag').filter(has_text='计划中').count() == 7
            await layout()
            await screenshot('plan')
            await route('#reports')
            assert await page.locator('.archive-card').count() == 2
            await route('#sources')
            assert await page.locator('.source-card').count() == 53
            await page.locator('#source-search').fill('case_workspace.py')
            assert await page.locator('.source-card').count() == 1
            await page.locator('#source-search').fill('no-such-source-checked')
            assert await page.locator('.empty-state').is_visible()
            await page.locator('#source-search').fill('')
            await page.locator('#source-project').select_option('madatools')
            assert await page.locator('.source-card').count() == 4
            await layout()
            await route(HASH + 'overview')
            await page.locator('#present-action').click()
            assert await page.locator('#present-action').get_attribute('aria-pressed') == 'true'
            assert '1 / 8' in await page.locator('#slide-position').inner_text()
            for step in range(7):
                await page.keyboard.press('ArrowRight')
                await page.wait_for_function('(n) => document.querySelector("#slide-position").textContent.includes(n + " / 8")', arg=step + 2)
            assert await page.locator('#slide-next').is_disabled()
            await page.keyboard.press('ArrowRight')
            assert page.url.endswith('/next')
            await page.keyboard.press('ArrowLeft')
            await page.wait_for_url('**/matrix')
            await page.keyboard.press('Escape')
            assert await page.locator('#present-action').get_attribute('aria-pressed') == 'false'
            await layout()
            await route(HASH + 'meshkit')
            await page.locator('.project-tabs a').filter(has_text='Gmsh').click()
            await page.wait_for_url('**/gmsh')
            await page.go_back()
            await page.wait_for_url('**/meshkit')
            await page.go_forward()
            await page.wait_for_url('**/gmsh')
            result['viewports'].append({'label': label, 'width': width, 'passed': True})
            if label == 'desktop':
                await route(HASH + 'overview')
                await page.pdf(path=str(ROOT / 'checks/report-print.pdf'), print_background=True, prefer_css_page_size=True)
                assert await page.locator('#print-deck .print-page').count() == 8
                import pymupdf
                pdf = pymupdf.open(ROOT / 'checks/report-print.pdf')
                assert len(pdf) == 8, ('Unexpected print page count', len(pdf))
                assert all(len(p.get_text()) > 250 for p in pdf)
                result['print_pages'] = len(pdf)
                await layout()
            await context.set_offline(True)
            await page.goto((ROOT / 'dist/index.html').as_uri() + HASH + 'foam', wait_until='load')
            assert await page.locator('.architecture-svg').count() == 1
            assert 'Foam-Agent' in await page.locator('.project-title-row h2').inner_text()
            result['offline'] = True
            await context.close()
        await browser.close()
    assert not result['errors'], result['errors']
    assert not result['failed_requests'], result['failed_requests']
    result['passed'] = True
    (ROOT / 'checks/browser-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False))

asyncio.run(main())
