#!/usr/bin/env python3
"""Check the new talk, presentation fit, archive, sources, offline use and print."""
from pathlib import Path
import asyncio
import json
import pymupdf
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'checks'/'briefing'
OUT.mkdir(exist_ok=True)
B=json.loads((ROOT/'content/briefing.json').read_text())
BASE=(ROOT/'dist/index.html').as_uri()

async def main():
    report={'errors':[],'viewports':[],'fit':[],'text_overflows':[]}
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        for label,width,height in [('desktop',1440,900),('projector',1366,768),('mobile',390,844)]:
            page=await browser.new_page(viewport={'width':width,'height':height})
            page.on('pageerror',lambda e:report['errors'].append(str(e)))
            await page.goto(BASE+'#report/2026-12-01/overview',wait_until='load')
            assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(label,'Normal navigation overflows viewport')
            assert await page.locator('[data-brief-slide="overview"]').count()==1
            assert await page.locator('.briefing-nav a').count()==7
            assert (await page.locator('.briefing-pager a[download]').get_attribute('href')).startswith('downloads/briefing-guide-20261201.md?v=')
            await page.locator('#present-action').click()
            for i,s in enumerate(B['slides']):
                if i:
                    await page.keyboard.press('ArrowRight')
                    await page.wait_for_function('(id)=>document.querySelector("[data-brief-slide]").dataset.briefSlide===id',arg=s['id'])
                assert f'{i+1} / 7' in await page.locator('#slide-position').inner_text()
                assert s['takeaway'] in await page.locator('.brief-takeaway').inner_text()
                assert '分钟' not in await page.locator('.briefing-meta').inner_text()
                assert s['time'] not in await page.locator('.briefing-meta').inner_text()
                if s['id']=='prime':
                    assert await page.locator('.brief-commercial-findings article').count()==3
                    assert '执行状态' in await page.locator('.brief-adapter-contract').inner_text()
                if s['id']=='foundation':
                    assert await page.locator('.brief-foundation-progress-table tbody tr').count()==3
                    assert await page.locator('.brief-foundation-integration>div').count()==2
                    assert await page.locator('.brief-foundation-findings').count()==0
                    assert '部分初步发现' in await page.locator('.brief-research-origin').inner_text()
                    assert '待组内对齐' in await page.locator('.brief-research-boundary').inner_text()
                if s['id']=='smesh':
                    assert await page.locator('.brief-node').count()==8
                    assert '失效' in await page.locator('[data-node-id="submesh"]').text_content()
                    assert await page.locator('[data-node-id="quality"]').count()==1
                main_text=await page.locator('#main-view').inner_text()
                assert all(t not in main_text for t in ['GModel','GEntity','SMESHDS','Hypothesis']),('Technical objects in primary story',s['id'])
                await page.evaluate('document.fonts.ready')
                metrics=await page.evaluate('''() => {
                  const a=document.querySelector('.briefing-slide').getBoundingClientRect();
                  const t=document.querySelector('#presentation-toolbar').getBoundingClientRect();
                  const spills=[...document.querySelectorAll('.brief-node')].flatMap(n=>{
                    const r=n.querySelector('rect');const x=+r.getAttribute('x'),w=+r.getAttribute('width');
                    return [...n.querySelectorAll('text')].filter(z=>{const b=z.getBBox();return b.x<x+4||b.x+b.width>x+w-4}).map(z=>z.textContent)
                  });
                  return {viewport:innerHeight,pageWidth:document.documentElement.scrollWidth,screenWidth:innerWidth,slideBottom:Math.round(a.bottom),toolbarTop:Math.round(t.top),spills};
                }''')
                assert metrics['pageWidth']<=metrics['screenWidth']+1,(label,s['id'],'horizontal page overflow')
                if label=='mobile' and 'graph' in s:
                    font=await page.evaluate('''()=>{const s=document.querySelector('.brief-graph');const t=document.querySelector('.brief-node-sub');return parseFloat(getComputedStyle(t).fontSize)*s.getScreenCTM().d}''')
                    assert font>=14,(s['id'],'Diagram labels too small',font)
                if label!='mobile':report['fit'].append({'viewport_label':label,'slide':s['id'],**metrics})
                if metrics['spills']:report['text_overflows'].append({'slide':s['id'],'labels':metrics['spills']})
                if 'graph' in s:
                    for j,reading in enumerate(s['graph']['reading']):
                        await page.locator('[data-reading-step="'+str(j)+'"]').click()
                        assert await page.locator('.brief-reading-caption').inner_text()==reading['text']
                        assert await page.locator('.brief-node.reading-selected').count()==len(reading['nodes'])
                        assert await page.locator('[data-reading-step="'+str(j)+'"]').get_attribute('aria-pressed')=='true'
                        fit=await page.evaluate('''() => ({bottom:document.querySelector('.briefing-slide').getBoundingClientRect().bottom,toolbar:document.querySelector('#presentation-toolbar').getBoundingClientRect().top})''')
                        if label!='mobile':
                            report['fit'].append({'viewport_label':label,'slide':s['id'],'reading_step':j,'slideBottom':round(fit['bottom']),'toolbarTop':round(fit['toolbar'])})
                    await page.locator('[data-reading-step="all"]').click()
                    assert await page.locator('.reading-dim').count()==0
                if label in ['desktop','projector'] or (label=='mobile' and s['id'] in ['gmsh','foundation']):
                    await page.screenshot(path=str(OUT/(label+'-'+s['id']+'.png')),full_page=label=='mobile')
                if s['refs']:
                    await page.locator('[data-brief-evidence]').click()
                    assert await page.locator('#evidence-dialog').is_visible()
                    assert await page.locator('#evidence-content a').count()==len(s['refs'])
                    await page.locator('#close-evidence').click()
            assert await page.locator('#slide-next').is_disabled()
            await page.keyboard.press('ArrowLeft')
            await page.wait_for_url('**/foundation')
            await page.keyboard.press('Escape')
            assert not await page.locator('#presentation-toolbar').is_visible()
            await page.locator('.brief-research-backup').click()
            await page.locator('#foundation-examples[open]').wait_for()
            assert await page.locator('.brief-foundation-findings article').count()==2
            assert await page.locator('.brief-predicate-table tbody tr').count()==3
            assert await page.locator('.brief-proof-downloads a').count()==2
            await page.evaluate('location.hash="#report/2026-12-01/ours"')
            await page.locator('.brief-layer-map-link').click()
            await page.locator('#architecture-layer-map').wait_for()
            assert await page.locator('.brief-layer-table tbody tr').count()==9
            assert 'L1 运行时基础' in await page.locator('.brief-layer-table tbody th').first.inner_text()
            assert 'L9 接入与集成' in await page.locator('.brief-layer-table tbody th').last.inner_text()
            assert await page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            await page.locator('.brief-layer-map-sources summary').click()
            assert await page.locator('.brief-layer-map-sources a').count()==len(B['layerCorrespondence']['refs'])
            await page.locator('.brief-layer-map-sources summary').click()
            await page.locator('.brief-layer-map').screenshot(path=str(OUT/(label+'-layer-map.png')))
            await page.locator('.brief-layer-map-return').click()
            await page.locator('[data-brief-slide="ours"]').wait_for()
            await page.goto(BASE+'#appendix/layers',wait_until='load')
            assert await page.locator('.brief-layer-table tbody tr').count()==9
            await page.evaluate('location.hash="#appendix/2026-12-01"')
            await page.locator('.brief-sample-list').wait_for()
            assert await page.locator('.brief-sample-list article').count()==5
            assert await page.locator('.brief-comparison tbody tr').count()==4
            await page.evaluate('location.hash="#reports"')
            await page.locator('.archive-card').first.wait_for()
            assert await page.locator('.archive-card').count()==3
            await page.locator('.archive-card a').last.click()
            await page.locator('.hero').wait_for()
            assert await page.locator('.work-card').count()==5
            await page.evaluate('location.hash="#report/2026-11-28/matrix"')
            await page.locator('#matrix-body').wait_for()
            assert await page.locator('#matrix-body tr').count()==9
            await page.evaluate('location.hash="#plan"')
            await page.locator('.brief-legacy-plan').wait_for()
            assert not await page.locator('.brief-legacy-plan').get_attribute('open')
            await page.locator('.brief-legacy-plan summary').click()
            await page.locator('[data-plan-layer="L8"]').click()
            assert '智能规划' in await page.locator('#blueprint-detail').inner_text()
            await page.evaluate('location.hash="#sources"')
            await page.locator('#source-search').wait_for()
            await page.locator('#source-search').fill('case_workspace.py')
            assert await page.locator('.source-card').count()==1
            if label=='desktop':
                await page.goto(BASE+'#report/2026-12-01/overview',wait_until='load')
                await page.pdf(path=str(OUT/'print.pdf'),print_background=True,prefer_css_page_size=True)
                pdf=pymupdf.open(OUT/'print.pdf')
                report['print_pages']=len(pdf)
                assert len(pdf)==7,('Unexpected print pages',len(pdf))
                assert all(len(p.get_text())>200 for p in pdf)
                await page.goto(BASE+'#report/2026-11-28/overview',wait_until='load')
                await page.pdf(path=str(OUT/'archive-print.pdf'),print_background=True,prefer_css_page_size=True)
                assert len(pymupdf.open(OUT/'archive-print.pdf'))==8
            report['viewports'].append(label)
            await page.close()
        await browser.close()
    (OUT/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))
    assert not report['errors'],report['errors']
    assert not report['text_overflows'],report['text_overflows']
    misses=[r for r in report['fit'] if r['slideBottom']>r['toolbarTop']-5]
    assert not misses,('Slides overlap presentation toolbar',misses)

asyncio.run(main())
