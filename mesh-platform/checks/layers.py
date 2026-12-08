"""Check the two-figure delivery structure and sentence-to-interface navigation."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urljoin, quote
import asyncio, hashlib, json, os, threading
import pymupdf
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parent.parent
B=json.loads((ROOT/'content/briefings/2026-12-08.json').read_text())
C=json.loads((ROOT/'content/foundation-assets/foundation-catalog-20261208.json').read_text())
OUT=ROOT/'checks/layers';OUT.mkdir(exist_ok=True)

async def main():
 base=os.environ.get('MESH_SITE_URL');server=None
 if not base:
  class Quiet(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
  threading.Thread(target=server.serve_forever,daemon=True).start()
  base=f'http://127.0.0.1:{server.server_port}/'
 result=dict(edition=B['edition'],base=base,errors=[],layouts=[],links=[],figures=[],downloads=[],legacy=[],print={})
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
  for label,w,hh in [('desktop',1440,1000),('projector',1366,768),('mobile',390,844)]:
   page=await browser.new_page(viewport=dict(width=w,height=hh))
   page.on('pageerror',lambda e:result['errors'].append(str(e)))
   await page.goto(base,wait_until='load');await page.locator('#main-view .layer-slide').wait_for()
   assert await page.locator('.layer-nav>a').count()==4
   assert await page.locator('.report-switch a').count()==4
   for s in B['slides']:
    await page.goto(base+'#report/'+B['id']+'/'+s['id'])
    article=page.locator('#main-view [data-brief-slide="'+s['id']+'"]');await article.wait_for()
    await page.wait_for_function('()=>[...document.querySelectorAll("#main-view .layer-diagram")].every(i=>i.complete&&i.naturalWidth>0)')
    assert await article.locator('.layer-figure-section').count()==2
    assert await article.locator('table').count()==1
    assert await article.locator('.layer-delivery-table tbody tr').count()==len(s['deliveries'])
    assert [x.strip() for x in await article.locator('thead th').all_text_contents()]==['数据或服务','要说清楚的内容','对下游的价值']
    assert not await article.locator('.read-api,.read-local-apis,.read-layer-apis').count()
    assert '分钟' not in await article.locator('.briefing-meta').inner_text()
    assert '八叉树' not in await article.inner_text()
    assert not await article.locator('code').count(),'Main report must explain deliveries rather than list function names'
    metrics=await article.evaluate('''a=>{
      let visible=e=>e.getClientRects().length&&getComputedStyle(e).display!=='none';
      let texts=[...a.querySelectorAll('.layer-delivery-point,.layer-figure-reading p,.layer-intro')].filter(visible);
      let clipped=texts.filter(e=>{let s=getComputedStyle(e);return s.overflow==='hidden'&&e.scrollHeight>e.clientHeight+2}).map(e=>e.textContent);
      return {overflow:document.documentElement.scrollWidth>innerWidth+2,minBody:Math.min(...texts.map(e=>parseFloat(getComputedStyle(e).fontSize))),clipped,diagrams:[...a.querySelectorAll('.layer-diagram')].map(i=>({naturalWidth:i.naturalWidth,width:i.getBoundingClientRect().width}))};
    }''')
    assert not metrics['overflow'] and not metrics['clipped'],(label,s['id'],metrics)
    assert metrics['minBody']>=18 and all(i['width']==1000 for i in metrics['diagrams'])
    result['layouts'].append(dict(viewport=label,layer=s['label'],**metrics))
    await page.screenshot(path=str(OUT/(label+'-'+s['id']+'-top.png')))
    await article.locator('.layer-deliveries').scroll_into_view_if_needed()
    await page.screenshot(path=str(OUT/(label+'-'+s['id']+'-table.png')))
    for r in s['deliveries']:
     for p in r['points']:
      selector='#'+r['id']+'-'+p['id']+' a'
      link=page.locator(selector);await link.scroll_into_view_if_needed()
      before=await page.evaluate('scrollY')
      assert await link.inner_text()==p['text']
      await link.click();detail=page.locator('.layer-detail');await detail.wait_for()
      assert await detail.locator('.layer-api-detail').count()==len(p['apis'])
      assert await detail.evaluate('(e)=>getComputedStyle(e).display')=='block'
      assert await detail.locator('.layer-selected-text').evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)')>=18
      assert p['text'] in await detail.inner_text()
      assert await detail.locator('.layer-api-name code').all_text_contents()==p['apis']
      assert not await page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
      for name in p['apis']:
       a=next(a for a in C['interfaces'] if a['name']==name)
       assert a['reader']['input'] in await detail.inner_text() and a['reader']['output'] in await detail.inner_text()
      if label=='desktop' and r['id']=='l3-boundary' and p['id']=='order':await page.screenshot(path=str(OUT/'l3-related-interface.png'))
      await detail.locator('.layer-return').first.click();await page.locator(selector).wait_for()
      await page.wait_for_function('(y)=>Math.abs(scrollY-y)<3',arg=before)
      assert await page.locator('#'+r['id']+'-'+p['id']+'.layer-return-focus').count()==1
      result['links'].append(dict(viewport=label,row=r['id'],point=p['id'],interfaces=p['apis']))
   await page.goto(base+'#report/'+B['id']+'/l1')
   await page.locator('#present-action').click()
   for i,s in enumerate(B['slides']):
    if i:await page.keyboard.press('ArrowRight')
    await page.locator('[data-brief-slide="'+s['id']+'"]').wait_for()
    assert await page.locator('#main-view .layer-diagram').count()==2
    assert not await page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
    await page.evaluate('scrollTo(0,document.body.scrollHeight)')
    a,t=await page.evaluate('''()=>[document.querySelector('.layer-slide').getBoundingClientRect().bottom,document.querySelector('#presentation-toolbar').getBoundingClientRect().top]''')
    assert a<t,(label,s['id'],'toolbar covers final content',a,t)
   # Returning from an interface preserves both scroll position and presentation.
   link=page.locator('.layer-delivery-point').first;await link.scroll_into_view_if_needed();y=await page.evaluate('scrollY')
   await link.click();await page.locator('.layer-detail').wait_for();await page.locator('.layer-return').first.click()
   await page.locator('.layer-slide').wait_for();assert await page.locator('body.briefing-present').count()==1
   await page.wait_for_function('(y)=>Math.abs(scrollY-y)<3',arg=y)
   await page.locator('#exit-presentation').click();assert not await page.locator('#presentation-toolbar').is_visible()
   if label=='desktop':
    for type in ['data','interfaces','native']:
     await page.goto(base+'#catalog/'+B['id']+'/'+type)
     await page.locator('[data-case-step]').select_option('all')
     await page.locator('[data-case-layer]').select_option('all')
     assert await page.locator('.case-catalog-card').count()==len(C[type])
    await page.goto(base+'#catalog/'+B['id']+'/interfaces?layer=L3')
    assert await page.locator('.case-catalog-card').count()==15
    await page.goto(base+'#report/'+B['id']+'/interfaces?section=read-group-L4')
    assert await page.locator('.case-catalog-card').count()==20
    for old,target in [('overview','l1'),('load','l3'),('read','l4'),('intersections','l2')]:
     await page.goto(base+'#report/'+B['id']+'/'+old)
     await page.locator('[data-brief-slide="'+target+'"]').wait_for()
    for date in ['2026-12-04','2026-12-01','2026-11-28']:
     await page.goto(base+'#report/'+date+'/overview');assert await page.locator('h1').count()>0
     assert not await page.locator('body.layer-current').count();result['legacy'].append(date)
    await page.goto(base+'#appendix/'+B['id']);assert await page.locator('.layer-audit>section').count()==8
    await page.goto(base+'#plan');assert await page.locator('.layer-audit').count()==1
    for d in B['downloads']:
     response=await page.request.get(urljoin(base,quote(d['url'],safe='/')));assert response.ok,(d,response.status)
     payload=await response.body();assert payload
     result['downloads'].append(dict(url=d['url'],bytes=len(payload)))
    # Check all figures at their real size, including text bounding boxes.
    svgpage=await browser.new_page(viewport=dict(width=1100,height=1200))
    for s in B['slides']:
     for f in s['figures']:
      svg=(ROOT/'src/report-assets/2026-12-08-layers'/f['name']).read_text()
      await svgpage.set_content('<html><body style="margin:0;width:1000px">'+svg+'</body></html>')
      metrics=await svgpage.evaluate('''()=>{
       let svg=document.querySelector('svg'),v=svg.viewBox.baseVal;
       return {outside:[...svg.querySelectorAll('text')].filter(t=>{let b=t.getBBox();return b.x<0||b.y<0||b.x+b.width>v.width+1||b.y+b.height>v.height+1}).map(t=>t.textContent),minFont:Math.min(...[...svg.querySelectorAll('text')].map(t=>parseFloat(getComputedStyle(t).fontSize)))};
      }''')
      assert not metrics['outside'],(f['name'],metrics)
      assert metrics['minFont']>=18,(f['name'],metrics)
      result['figures'].append(dict(name=f['name'],reused=f['reused'],**metrics))
      if not f['reused']:await svgpage.locator('svg').screenshot(path=str(OUT/'l2-services.png'))
    await svgpage.close()
    await page.goto(base+'#report/'+B['id']+'/l1')
    await page.evaluate('dispatchEvent(new Event("beforeprint"))')
    await page.wait_for_function('()=>[...document.querySelectorAll("#print-deck img")].every(i=>i.complete&&i.naturalWidth>0)')
    assert await page.locator('#print-deck>.print-page').count()==4
    await page.pdf(path=str(OUT/'layers.pdf'),print_background=True,prefer_css_page_size=True)
    doc=pymupdf.open(OUT/'layers.pdf');compact=lambda t:''.join(t.split());alltext=compact(''.join(p.get_text() for p in doc))
    missing=[]
    for s in B['slides']:
     for t in [s['title'],s['takeaway'],s['intro']]+[p['text'] for r in s['deliveries'] for p in r['points']]:
      if compact(t) not in alltext:missing.append(t[:90])
    assert not missing,missing
    blank=[i+1 for i,p in enumerate(doc) if len(compact(p.get_text()))<20]
    assert not blank,blank
    result['print']=dict(pages=len(doc),missing=missing,blank_pages=blank)
    await page.close()
   else:await page.close()
  await browser.close()
 if server:server.shutdown()
 assert not result['errors'],result['errors']
 (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(passed=True,layout_checks=len(result['layouts']),delivery_links=len(result['links']),figures=result['figures'],downloads=len(result['downloads']),print=result['print']),ensure_ascii=False))

if __name__=='__main__':asyncio.run(main())
