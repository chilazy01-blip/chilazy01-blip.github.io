"""Build the current report and an offline, category-addressable sample catalog."""
import json
import shutil
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent

def example_card(asset):
    key = escape(asset['id'])
    title = escape(asset['name'])
    num = key.rsplit('_', 1)[1]
    center = ' / '.join(f'{v * 1000:.2f}' for v in asset['com'])
    header = '<thead><tr><th></th>' + ''.join(f'<th scope="col">{k}</th>' for k in 'XYZ') + '</tr></thead>'
    matrix = ''.join('<tr><th scope="row">'+axis+'</th>'+''.join(f'<td>{v:.5g}</td>' for v in row)+'</tr>' for axis,row in zip('XYZ',asset['inertia']))
    note = f'<p class="note">{escape(asset["note"])}</p>' if asset['note'] else ''
    visual_note = ('<p class="note appearance-note">原配图是平面幕布，三维模型渲染可见向后延伸的箱状结构。</p>'
                   if key == 'prompt_home-entertainment-items_969' else '')
    demo = '<a class="demo-link" href="../models/index.html?model=bed-001">查看平台床三维与按压演示 →</a>' if key == 'prompt_bedroom-living-furniture_001' else ''
    if key == 'prompt_deep-cleaning-equipment_962':
        demo = '<a class="demo-link" href="../models/index.html?model=sponge-962">观看压板压缩、快速释放与跌落 →</a>'
    return f'''<article class="sample" id="{key}"><div class="photo"><a class="enlarge" href="renders/{key}.webp" aria-label="放大{title}的模型渲染图"><img src="renders/{key}.webp" alt="{title}的原始三维模型棚拍渲染" loading="lazy" width="1200" height="900"></a></div>
<div class="image-tools"><a class="enlarge" href="renders/{key}.webp">放大渲染图</a><a class="compare" href="images/{key}.webp" data-render="renders/{key}.webp">与原配图对照</a></div>{visual_note}
<div class="sample-info"><span class="sample-id">资产 {num}</span><h3>{title}</h3><p class="mass">{asset['mass']:.5g} <small>kg</small></p>
<dl><dt>名义尺寸</dt><dd>{asset['length']:.4g} m · {escape(asset['length_basis'])}</dd>
<dt>质心 XYZ</dt><dd class="vector">{center} mm</dd>
<dt>质量依据</dt><dd>{escape(asset['basis'])}</dd>
<dt>变形处理</dt><dd>{escape(asset['route'])}</dd></dl>{note}{demo}
<details><summary>质心处惯量矩阵 <small>kg·m²</small></summary><table aria-label="{title}的完整惯量矩阵">{header}<tbody>{matrix}</tbody></table></details></div></article>'''

def build(public):
    data = json.loads((HERE/'examples.json').read_text())
    cats = data['categories']
    dest = public/'library-physics'
    dest.mkdir(exist_ok=True)
    for folder in ['images', 'renders']:
        for c in cats:
            for a in c['examples']:
                if not (HERE/folder/(a['id'] + '.webp')).is_file():
                    raise FileNotFoundError(f"{folder}/{a['id']}.webp")
        shutil.copytree(HERE/folder, dest/folder, dirs_exist_ok=True)
    for name in ['catalog.css','catalog.js','examples.json']:
        shutil.copy2(HERE/name, dest/name)
    nav = ''.join(f'<a href="#{c["id"]}"><span>{escape(c["title"])}</span><small>{c["total"]:,}</small></a>' for c in cats)
    options = ''.join(f'<option value="{c["id"]}">{escape(c["title"])} · {c["total"]:,} 件</option>' for c in cats)
    panels = []
    for c in cats:
        cards = ''.join(example_card(x) for x in c['examples'])
        panels.append(f'''<section class="category" id="{c["id"]}" aria-labelledby="title-{c["id"]}"><header class="category-head"><div><h2 id="title-{c["id"]}">{escape(c["title"])}</h2><p>本类 {c["total"]:,} 件均已赋值，其中本轮补齐 {c["new"]:,} 件，沿用 {c["retained"]:,} 件。</p></div></header><div class="samples">{cards}</div></section>''')
    page = (HERE/'catalog.html').read_text().replace('{{nav}}',nav).replace('{{options}}',options).replace('{{panels}}',''.join(panels))
    (dest/'index.html').write_text(page)
    covers = [('bedroom-living-furniture',0),('home-fitness-equipment',0),('deep-cleaning-equipment',2)]
    tiles = []
    for cat, i in covers:
        c = next(c for c in cats if c['id']==cat)
        a = c['examples'][i]
        tiles.append(f'''<a class="mass-tile" href="library-physics/index.html#{c['id']}"><img src="library-physics/renders/{a['id']}.webp" alt="{escape(a['name'])}"><div><small>{escape(c['title'])}</small><strong>{escape(a['name'])}</strong><span>{a['mass']:.4g} kg</span></div></a>''')
    return (HERE/'section.html').read_text().replace('{{tiles}}',''.join(tiles))
