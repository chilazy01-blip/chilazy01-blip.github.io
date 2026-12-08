"""Ensure public interfaces remain visible and directly reachable in each chapter."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import asyncio, json, os, threading
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parent.parent
B=json.loads((ROOT/'content/briefings/2026-12-08.json').read_text())
if B.get('edition')=='two-figures-one-table-v5':
 from layers import main as layers_main
 asyncio.run(layers_main())
 raise SystemExit(0)
C=json.loads((ROOT/'content/foundation-assets/foundation-catalog-20261208.json').read_text())
OUT=ROOT/'checks/interface-navigation';OUT.mkdir(exist_ok=True)

async def main():
 server=None
 base=os.environ.get('MESH_SITE_URL')
 if not base:
  class Quiet(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
  threading.Thread(target=server.serve_forever,daemon=True).start()
  base=f'http://127.0.0.1:{server.server_port}/'
 results=dict(chapters=[],layers=[],errors=[])
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
  for label,w,h in [('desktop',1440,1000),('projector',1366,768),('mobile',390,844)]:
   page=await browser.new_page(viewport=dict(width=w,height=h))
   page.on('pageerror',lambda e:results['errors'].append(str(e)))
   await page.goto(base+'#report/'+B['id']+'/overview');await page.locator('.read-layer-apis').wait_for()
   for i,stage in enumerate(B['stages']):
    item=page.locator('.read-stage-flow>li').nth(i)
    text=await item.inner_text()
    assert all(name in text for name in stage['apis'])
   await page.locator('.read-stage-flow .read-expand').nth(0).click()
   await page.locator('#main-view #public-interfaces').wait_for()
   assert 'section=public-interfaces' in page.url
   for s in B['slides']:
    names=[n for k in s['sections'] if k['type']=='calls' for n in k['names']]
    if not names:continue
    await page.goto(base+'#report/'+B['id']+'/'+s['id'])
    preview=page.locator('.read-local-apis');await preview.wait_for()
    assert await preview.locator('li').count()==len(names)
    preview_text=await preview.inner_text()
    assert all(name in preview_text for name in names)
    assert await preview.evaluate('(e)=>e.compareDocumentPosition(document.querySelector(".read-context")) & Node.DOCUMENT_POSITION_FOLLOWING')
    if s['id']=='load':await page.screenshot(path=str(OUT/(label+'-load.png')),full_page=False)
    await preview.locator('.read-api-jump').click()
    target=page.locator('#main-view #public-interfaces');await target.wait_for()
    assert 'section=public-interfaces' in page.url
    await page.wait_for_function('()=>{let e=document.querySelector("#main-view #public-interfaces");return e&&e.getBoundingClientRect().top>=0&&e.getBoundingClientRect().top<=140}')
    box=await target.bounding_box();assert box and 0<=box['y']<=140,(label,s['id'],box)
    assert await target.locator('.read-api').count()==len(names)
    for card in await target.locator('.read-api').all():
     text=await card.inner_text();assert '传入什么' in text and '得到什么' in text
    assert not await page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
    # Repeating the current bookmark must still scroll to the section.
    await preview.locator('.read-api-jump').click()
    box=await target.bounding_box();assert 0<=box['y']<=140
    results['chapters'].append(dict(viewport=label,chapter=s['id'],interfaces=len(names)))
   for layer in ['L1','L2','L3','L4']:
    await page.locator('.read-layer-apis a[href$="read-group-'+layer+'"]').click()
    target=page.locator('#main-view #read-group-'+layer);await target.wait_for()
    assert 'section=read-group-'+layer in page.url
    assert await target.locator('.read-api').count()==sum(a['group']==layer for a in C['interfaces'])
    await page.wait_for_function('(layer)=>{let e=document.querySelector("#main-view #read-group-"+layer);return e&&e.getBoundingClientRect().top>=0&&e.getBoundingClientRect().top<=140}',arg=layer)
    box=await target.bounding_box();assert box and 0<=box['y']<=140,(label,layer,box)
    results['layers'].append(dict(viewport=label,layer=layer,count=await target.locator('.read-api').count()))
   assert await page.locator('.read-api-group>.read-api').count()==56
   await page.screenshot(path=str(OUT/(label+'-L4.png')))
   await page.goto(base+'#report/'+B['id']+'/runtime')
   await page.locator('#present-action').click()
   assert await page.locator('.read-local-apis').is_visible()
   await page.locator('.read-api-jump').click();await page.locator('#public-interfaces').wait_for()
   await page.locator('#exit-presentation').click()
   await page.goto(base+'#report/2026-12-04/overview')
   assert not await page.locator('.read-layer-apis').count()
   await page.close()
  await browser.close()
 if server:server.shutdown()
 assert not results['errors'],results['errors']
 (OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(passed=True,chapters=len(results['chapters']),layers=results['layers']),ensure_ascii=False))

if __name__=='__main__':asyncio.run(main())
