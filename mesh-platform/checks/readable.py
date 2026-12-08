"""Check the content-first report without requiring it to fit one screen."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import quote
import asyncio, hashlib, json, os, threading
import pymupdf
from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'checks/readability';OUT.mkdir(exist_ok=True)
B=json.loads((ROOT/'content/briefings/2026-12-08.json').read_text())
if B.get('edition')=='two-figures-one-table-v5':
 from layers import main as layers_main
 asyncio.run(layers_main())
 raise SystemExit(0)
C=json.loads((ROOT/'content/foundation-assets/foundation-catalog-20261208.json').read_text())
BASE=os.environ.get('MESH_SITE_URL')

def content_review():
 assert B['edition']=='readable-workflow-v4' and len(B['slides'])==17
 assert len(B['requirements'])==8
 for s in B['slides']:
  assert len(s['intro'])>=2 and len(s['context'])>=40
  for block in s['sections']:
   if block['type'] in ('flow','relations','choices'):
    for n in block['nodes']:
     assert n['title'].endswith('。') and len(n['body'])>=30 and n['transfer'].endswith('。'),(s['id'],n)
 assert {a['name'] for a in C['interfaces']} == {a['name'] for a in C['interfaces'] if a.get('reader',{}).get('purpose') and a['reader'].get('input') and a['reader'].get('output')}
 assert all(d['reader']['description'] and d['reader']['usage'] for d in C['data'])
 assert len(C['interfaces'])==56 and len(C['data'])==30
 assert '八叉树' not in json.dumps(B['slides'],ensure_ascii=False)
 assert next(s for s in B['slides'] if s['id']=='load')['sections'][0]['type']=='relations'
 assert next(s for s in B['slides'] if s['id']=='halfedges')['sections'][0]['type']=='choices'

async def main():
 global BASE
 content_review()
 server=None
 if not BASE:
  class Quiet(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
  threading.Thread(target=server.serve_forever,daemon=True).start()
  BASE=f'http://127.0.0.1:{server.server_port}/'
 result=dict(edition=B['edition'],errors=[],layouts=[],catalogs=[],downloads=[],legacy=[],print={})
 async with async_playwright() as pw:
  browser=await pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  for label,width,height in [('desktop',1440,1000),('projector',1366,768),('mobile',390,844)]:
   page=await browser.new_page(viewport=dict(width=width,height=height))
   page.on('pageerror',lambda e:result['errors'].append(str(e)))
   await page.goto(BASE,wait_until='load');await page.locator('#main-view .readable-slide').wait_for()
   assert await page.locator('.report-switch a').count()==4
   assert await page.locator('#main-view .read-stage-flow>li').count()==5
   await page.locator('.read-stage-flow>li h3 a').nth(1).click()
   await page.locator('[data-brief-slide="surface"]').wait_for()
   await page.locator('[data-read-chapter]').select_option('#report/'+B['id']+'/halfedges')
   await page.locator('[data-brief-slide="halfedges"]').wait_for()
   assert await page.locator('.read-choice-branches>section').count()==2
   for mode in ['reading','present']:
    if mode=='present':await page.locator('#present-action').click()
    for s in B['slides']:
     await page.goto(BASE+'#report/'+B['id']+'/'+s['id'])
     await page.locator('[data-brief-slide="'+s['id']+'"]').wait_for()
     await page.evaluate('document.fonts.ready')
     article=page.locator('#main-view .readable-slide')
     text=await article.inner_text()
     assert s['title'] in text and s['takeaway'] in text and s['context'] in text
     assert all(p in text for p in s['intro'])
     assert '分钟' not in await page.locator('.briefing-meta').inner_text()
     assert '八叉树' not in text
     for block in s['sections']:
      if block['type']=='prose':assert all(p in text for p in block['paragraphs'])
      if block['type'] in ('flow','relations','choices'):assert all(n['title'] in text and n['body'] in text and n['transfer'] in text for n in block['nodes'])
     metrics=await page.evaluate('''()=>{
      let a=document.querySelector('.readable-slide');
      let visible=e=>{let s=getComputedStyle(e);return s.display!=='none'&&s.visibility!=='hidden'&&e.getClientRects().length};
      let body=[...a.querySelectorAll('.read-intro p,.read-flow-node p:not(.read-responsibility),.read-io dd')].filter(visible);
      let clipped=[...a.querySelectorAll('p,h2,h3,td,dd')].filter(visible).filter(e=>{let s=getComputedStyle(e);return (s.overflowY==='hidden'&&e.scrollHeight>e.clientHeight+2)||(s.webkitLineClamp!=='none'&&s.webkitLineClamp!=='')}).map(e=>e.textContent.slice(0,80));
      let svgs=[...a.querySelectorAll('svg')].filter(visible);
      let fonts=svgs.flatMap(svg=>[...svg.querySelectorAll('text')].map(t=>parseFloat(getComputedStyle(t).fontSize)*Math.abs(svg.getScreenCTM().a)));
      let outside=svgs.flatMap(svg=>[...svg.querySelectorAll('text')].filter(t=>{let b=t.getBBox(),v=svg.viewBox.baseVal;return b.x<0||b.y<0||b.x+b.width>v.width+1||b.y+b.height>v.height+1}).map(t=>t.textContent));
      return {height:Math.round(a.getBoundingClientRect().height),overflow:document.documentElement.scrollWidth>innerWidth+2,minBody:Math.min(...body.map(e=>parseFloat(getComputedStyle(e).fontSize))),clipped,minDiagramFont:fonts.length?Math.min(...fonts):null,outside};
     }''')
     result['layouts'].append(dict(viewport=label,mode=mode,chapter=s['id'],**metrics))
     assert not metrics['overflow'],(label,mode,s['id'],metrics)
     assert not metrics['clipped'] and not metrics['outside'],(label,s['id'],metrics)
     assert metrics['minBody']>=18,(label,s['id'],metrics)
     assert metrics['minDiagramFont'] is None or metrics['minDiagramFont']>=17,(label,s['id'],metrics)
     if mode=='reading' and s['id'] in ['overview','load','read','halfedges','query','edit','runtime','data','interfaces','coverage']:
      await page.screenshot(path=str(OUT/f'{label}-{s["id"]}-top.png'))
      target=article.locator('.read-flow-node,.read-relation-node,.read-choice-branches,.read-api,.read-table').first
      if await target.count():
       await target.scroll_into_view_if_needed()
       await page.screenshot(path=str(OUT/f'{label}-{s["id"]}-detail.png'))
     if mode=='present':
      await page.evaluate('window.scrollTo(0,document.body.scrollHeight)')
      assert await page.locator('#exit-presentation').is_visible()
      boxes=await page.evaluate('''()=>{let a=document.querySelector('.readable-slide').getBoundingClientRect(),t=document.querySelector('#presentation-toolbar').getBoundingClientRect();return [a.bottom,t.top]}''')
      assert boxes[0]<boxes[1],('bottom content hidden by toolbar',label,s['id'],boxes)
    if mode=='present':
     await page.locator('#exit-presentation').click()
     assert not await page.locator('#presentation-toolbar').is_visible()
   if label=='desktop':
    await page.goto(BASE+'#report/'+B['id']+'/interfaces')
    assert await page.locator('.read-api-group').count()==4
    assert await page.locator('.read-api-group>.read-api').count()==56
    await page.goto(BASE+'#report/'+B['id']+'/data')
    assert await page.locator('.read-table tbody tr').count()==30
    for type in ['data','interfaces','native']:
     await page.goto(BASE+'#catalog/'+B['id']+'/'+type)
     await page.locator('[data-case-step]').select_option('all')
     assert await page.locator('.case-catalog-card').count()==len(C[type])
     await page.locator('[data-case-search]').fill('临时')
     await page.locator('[data-case-layer]').select_option('L1')
     filtered=await page.locator('.case-catalog-card').count();assert filtered>0
     result['catalogs'].append(dict(type=type,total=len(C[type]),filtered=filtered))
     a=next(x for x in C[type] if x.get('layer',x.get('group'))=='L1')
     await page.goto(BASE+'#catalog/'+B['id']+'/'+type+'/'+a['id'])
     await page.locator('#catalog-'+a['id']+'[open]').wait_for()
     if type!='native':assert await page.locator('details[open] .case-reader-explanation').is_visible()
    template=next(a for a in C['native'] if a['name']=='GEO::Attribute<T>')
    await page.goto(BASE+'#catalog/'+B['id']+'/native/'+template['id'])
    assert 'GEO::Attribute<T>' in await page.locator('details[open] .case-record-body').inner_text()
    for d in B['downloads']:
     response=await page.request.get(BASE+quote(d['url'],safe='/'));assert response.ok,(d,response.status)
     payload=await response.body();assert payload
     if d['url'].endswith('.pdf'):
      doc=pymupdf.open(stream=payload,filetype='pdf')
      assert not any(link.get('kind') in (pymupdf.LINK_LAUNCH,pymupdf.LINK_GOTOR) or 'file://' in str(link) or '/data1/' in str(link) for p in doc for link in p.get_links())
     result['downloads'].append(dict(url=d['url'],bytes=len(payload)))
    for date in ['2026-12-04','2026-12-01','2026-11-28']:
     await page.goto(BASE+'#report/'+date+'/overview')
     await page.wait_for_timeout(80)
     assert await page.locator('h1').count()>0 and not await page.locator('body.readable-current').count()
     result['legacy'].append(date)
    await page.goto(BASE+'#report/'+B['id']+'/load')
    await page.locator('[data-brief-evidence]').click()
    assert '2026.12.08' in await page.locator('#evidence-content').inner_text()
    await page.locator('#close-evidence').click()
    await page.goto(BASE+'#appendix/'+B['id'])
    assert await page.locator('.read-download-links a').count()>=20
    await page.goto(BASE+'#plan')
    assert await page.locator('.read-requirements>section').count()==8
    await page.goto(BASE+'#report/'+B['id']+'/overview')
    await page.evaluate('window.dispatchEvent(new Event("beforeprint"))')
    assert await page.locator('#print-deck>.print-page').count()==17
    await page.pdf(path=str(OUT/'readable-report.pdf'),print_background=True,prefer_css_page_size=True)
    doc=pymupdf.open(OUT/'readable-report.pdf')
    compact=lambda t:''.join(t.split())
    all_text=compact(''.join(p.get_text() for p in doc))
    missing=[]
    for s in B['slides']:
     for text in [s['title'],s['context'],*s['intro']]:
      if compact(text) not in all_text:missing.append((s['id'],text[:60]))
     for k in s['sections']:
      if k['type'] in ('flow','relations','choices'):
       for n in k['nodes']:
        for t in n.values():
         if compact(t) not in all_text:missing.append((s['id'],t[:60]))
    assert not missing,missing
    blank=[i+1 for i,p in enumerate(doc) if len(compact(p.get_text()))<30]
    assert not blank,('almost blank print pages',blank)
    result['print']=dict(pages=len(doc),missing=missing,almost_blank_pages=blank)
    await page.route('**/*',lambda route:route.abort() if not route.request.url.startswith(BASE) else route.continue_())
    await page.goto(BASE+'#report/'+B['id']+'/overview');await page.locator('#main-view .readable-slide').wait_for()
    assert await page.locator('#main-view .read-stage-flow>li').count()==5
   else:
    await page.goto(BASE+'#catalog/'+B['id']+'/interfaces/'+C['interfaces'][0]['id'])
    await page.locator('details[open]').wait_for()
    assert not await page.evaluate('document.documentElement.scrollWidth>innerWidth+2')
   await page.close()
  await browser.close()
 if server:server.shutdown()
 assert not result['errors'],result['errors']
 screenshots=sorted(OUT.glob('desktop-*-detail.png'))
 sheet=Image.new('RGB',(1000,400*((len(screenshots)+1)//2)), '#e8eae3');draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(screenshots):
  im=Image.open(p);im.thumbnail((490,355));x=(i%2)*500;y=(i//2)*400
  sheet.paste(im,(x,y+30));draw.text((x+10,y+8),p.stem,fill='#173d32')
 sheet.save(OUT/'contact-sheet.png')
 (OUT/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(dict(passed=True,layout_checks=len(result['layouts']),catalogs=result['catalogs'],downloads=len(result['downloads']),print=result['print']),ensure_ascii=False))

if __name__=='__main__':asyncio.run(main())
