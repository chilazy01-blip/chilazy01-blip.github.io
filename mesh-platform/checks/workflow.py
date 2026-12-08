"""Check workflow navigation, readable layouts, catalog contracts and downloads."""
from pathlib import Path
import asyncio, json, os, threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import quote
import pymupdf
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'checks/workflow';OUT.mkdir(exist_ok=True)
B=json.loads((ROOT/'content/briefings/2026-12-08.json').read_text())
if B.get('edition')=='two-figures-one-table-v5':
 from layers import main as layers_main
 asyncio.run(layers_main())
 raise SystemExit(0)
C=json.loads((ROOT/'content/foundation-assets/foundation-catalog-20261208.json').read_text())
BASE=os.environ.get('MESH_SITE_URL')
if B.get('edition')=='readable-workflow-v4':
 from readable import main as readable_main
 asyncio.run(readable_main())
 raise SystemExit(0)

async def main():
 global BASE
 server=None
 if not BASE:
  class QuietHandler(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT/'dist')))
  threading.Thread(target=server.serve_forever,daemon=True).start()
  BASE=f'http://127.0.0.1:{server.server_port}/'
 result=dict(errors=[],layouts=[],downloads=[],catalogs=[],legacy=[],print={})
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for label,width,height in [('desktop',1440,1000),('projector',1366,768),('mobile',390,844)]:
   page=await browser.new_page(viewport=dict(width=width,height=height))
   page.on('pageerror',lambda e:result['errors'].append(str(e)))
   await page.goto(BASE,wait_until='load');await page.locator('.workflow-slide').wait_for()
   assert await page.locator('.report-switch a').count()==4
   assert '流程与接口' in await page.locator('.report-switch').inner_text()
   assert await page.locator('.case-baseline-large li').count()==5
   # Diagram steps navigate to real content, with a route back to the baseline.
   await page.locator('.case-baseline-large li a').nth(1).click()
   await page.locator('[data-brief-slide="surface"]').wait_for()
   assert await page.locator('.case-current').count()==1
   await page.locator('.case-reference-links a').first.click()
   await page.locator('[data-brief-slide="overview"]').wait_for()
   await page.locator('#present-action').click()
   for i,s in enumerate(B['slides']):
    if i:
     await page.keyboard.press('ArrowRight');await page.locator('[data-brief-slide="'+s['id']+'"]').wait_for()
    await page.evaluate('document.fonts.ready')
    assert s['takeaway'] in await page.locator('.brief-takeaway').inner_text()
    assert '分钟' not in await page.locator('.briefing-meta').inner_text()
    assert '八叉树' not in await page.locator('.workflow-slide').inner_text()
    assert not await page.locator('.case-notes').is_visible()
    metrics=await page.evaluate('''()=>{
     const article=document.querySelector('.workflow-slide'),a=article.getBoundingClientRect(),toolbar=document.querySelector('#presentation-toolbar').getBoundingClientRect();
     const diagrams=[...article.querySelectorAll('svg')], fonts=diagrams.flatMap(svg=>[...svg.querySelectorAll('text')].map(t=>parseFloat(getComputedStyle(t).fontSize)*Math.abs(svg.getScreenCTM().a)));
     const outside=diagrams.flatMap(svg=>[...svg.querySelectorAll('text')].filter(t=>{let b=t.getBBox(),v=svg.viewBox.baseVal;return b.x<0||b.y<0||b.x+b.width>v.width+1||b.y+b.height>v.height+1}).map(t=>t.textContent));
     return {bottom:Math.round(a.bottom),toolbar:Math.round(toolbar.top),overflow:document.documentElement.scrollWidth>innerWidth+2,minDiagramFont:fonts.length?Math.min(...fonts):null,outside};
    }''')
    result['layouts'].append(dict(viewport=label,slide=s['id'],**metrics))
    assert not metrics['overflow'],(label,s['id'],metrics)
    assert not metrics['outside'],(label,s['id'],metrics)
    if label!='mobile':
     assert metrics['bottom'] <= metrics['toolbar']-12,(label,s['id'],'toolbar overlap',metrics)
     assert metrics['minDiagramFont'] is None or metrics['minDiagramFont'] >= 18,(label,s['id'],'diagram too small',metrics)
     await page.screenshot(path=str(OUT/f'{label}-{s["id"]}.png'))
    elif s['id'] in ['overview','read','query']:
     await page.screenshot(path=str(OUT/f'{label}-{s["id"]}.png'),full_page=True)
   if label=='mobile':
    assert await page.locator('#exit-presentation').is_visible()
    await page.locator('#exit-presentation').click()
    assert not await page.locator('#presentation-toolbar').is_visible()
   else:await page.keyboard.press('Escape')
   await page.goto(BASE+'#report/'+B['id']+'/read')
   await page.locator('.case-notes summary').click()
   assert await page.locator('.case-notes p').first.is_visible()
   if label=='desktop':
    for item in B['downloads']:
     response=await page.request.get(BASE+quote(item['url'],safe='/'))
     assert response.ok,(item,response.status)
     payload=await response.body()
     if item['url'].endswith('.pdf'):
      document=pymupdf.open(stream=payload,filetype='pdf')
      assert not any(link.get('kind') in (pymupdf.LINK_LAUNCH,pymupdf.LINK_GOTOR) or 'file://' in str(link) or '/data1/' in str(link) for p in document for link in p.get_links())
     result['downloads'].append(dict(url=item['url'],bytes=len(payload)))
    await page.goto(BASE+'#catalog/'+B['id']+'/interfaces?step=surface')
    await page.locator('[data-case-step]').wait_for()
    assert await page.locator('[data-case-step]').input_value()=='surface'
    assert await page.locator('.case-catalog-card').count()==sum('surface' in a['flow_steps'] for a in C['interfaces'])
    for type in ['data','interfaces','native']:
     await page.goto(BASE+'#catalog/'+B['id']+'/'+type)
     await page.locator('[data-case-step]').select_option('all')
     await page.locator('[data-case-catalog]').wait_for()
     assert await page.locator('.case-catalog-card').count()==len(C[type])
     await page.locator('[data-case-search]').fill('临时')
     await page.locator('[data-case-layer]').select_option('L1')
     count=await page.locator('.case-catalog-card').count();assert count>0
     result['catalogs'].append(dict(type=type,total=len(C[type]),filtered=count))
     a=next(x for x in C[type] if x.get('layer',x.get('group'))=='L1')
     await page.goto(BASE+'#catalog/'+B['id']+'/'+type+'/'+a['id'])
     await page.locator('#catalog-'+a['id']+'[open]').wait_for()
    await page.goto(BASE+'#catalog/'+B['id']+'/native/'+next(a['id'] for a in C['native'] if a['name']=='GEO::Attribute<T>'))
    assert 'GEO::Attribute<T>' in await page.locator('details[open] .case-record-body').inner_text()
    for date in ['2026-12-04','2026-12-01','2026-11-28']:
     await page.goto(BASE+'#report/'+date+'/overview')
     await page.wait_for_timeout(100)
     assert await page.locator('h1,h2').count()>0
     result['legacy'].append(date)
    await page.goto(BASE+'#appendix/'+B['id'])
    assert await page.locator('.case-download-categories a').count()==3
    await page.goto(BASE+'#plan')
    assert await page.locator('.case-table').count()>0
    await page.goto(BASE+'#report/'+B['id']+'/overview')
    await page.evaluate('window.print=()=>{}');await page.locator('#print-action').click()
    await page.emulate_media(media='print')
    await page.pdf(path=str(OUT/'workflow-briefing.pdf'),print_background=True,prefer_css_page_size=True)
    doc=pymupdf.open(OUT/'workflow-briefing.pdf')
    result['print']=dict(pages=len(doc),text_pages=[len(p.get_text()) for p in doc])
    assert len(doc)==len(B['slides']),result['print']
    assert all(s['title'] in ''.join(p.get_text() for p in doc).replace('\n','') for s in B['slides'])
   await page.close()
  # File-based reading works without a local server or API requests.
  page=await browser.new_page();await page.goto((ROOT/'dist/index.html').as_uri())
  await page.locator('.workflow-slide').wait_for()
  await page.goto((ROOT/'dist/index.html').as_uri()+'#catalog/'+B['id']+'/interfaces')
  assert await page.locator('.case-catalog-card').count()==len(C['interfaces'])
  await browser.close()
 if server:server.shutdown()
 assert not result['errors'],result['errors']
 for label in ['desktop','projector']:
  tiles=[]
  for s in B['slides']:
   im=Image.open(OUT/f'{label}-{s["id"]}.png').convert('RGB');im.thumbnail((450,290));tile=Image.new('RGB',(470,325),'#e1eaf0');tile.paste(im,((470-im.width)//2,8));ImageDraw.Draw(tile).text((12,304),s['id'],fill='#204e63');tiles.append(tile)
  sheet=Image.new('RGB',(1410,325*((len(tiles)+2)//3)),'white')
  for i,im in enumerate(tiles):sheet.paste(im,((i%3)*470,(i//3)*325))
  sheet.save(OUT/f'{label}-contact-sheet.png')
 (ROOT/'checks/workflow-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(result,ensure_ascii=False,indent=2))

asyncio.run(main())
