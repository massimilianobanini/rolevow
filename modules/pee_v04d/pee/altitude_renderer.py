"""Render elevation tags and environmental features from the authorized view only."""
from xml.etree import ElementTree as ET
from .player_renderer import render
from textwrap import wrap
NS='http://www.w3.org/2000/svg';ET.register_namespace('',NS)
def tag(name):return '{'+NS+'}'+name

def draw(v,o):
    root=ET.fromstring(render(v,{**o,'labels':False}));_,_,w,h=map(float,root.attrib['viewBox'].split());k=o['size'];cells={tuple(c) for r in v['rooms'] for c in r['cells']};ox=min(x[0] for x in cells);oy=min(x[1] for x in cells)
    palette={'light':('#f5f2e9','#1b2633','#294f67'),'dark':('#16222f','#f4f6f7','#385a73'),'contrast':('#fff','#000','#111')};bg,ink,accent=palette[o['theme']]
    def add(name,attrs,content=None):
        n=ET.SubElement(root,tag(name),{key:str(value) for key,value in attrs.items()});n.text=content;return n
    def txt(x,y,t,size=11,color=None,anchor='start'):
        add('text',{'x':x,'y':y,'font-family':'sans-serif','font-size':size,'fill':color or ink,'text-anchor':anchor},''.join(c for c in str(t) if ord(c)>=32))
    if v.get('environment'):
        from .environment_symbols import insert_symbols
        insert_symbols(root,v,k,ox,oy,o['theme'])
    groups={};rows=[]
    def entry(at,code,description,kind):
        q=tuple(at)
        if q not in cells:return
        groups.setdefault(q,[]).append((code,kind));rows.extend(wrap(f'{code} · x{q[0]}, y{q[1]} · {description}',max(32,int((w-64)/6))) or [code])
    for i,x in enumerate(v.get('elevations',[]),1):entry(x['at'],f'Q{i}',f'Quota del suolo {x["tag"]}', 'height')
    for i,x in enumerate(v.get('environment',[]),1):
        code=f'E{i}';coordinates=', '.join(f'({q[0]},{q[1]})' for q in x['cells']);q=x['cells'][0]
        # Show same marker on every observed cell; one index entry only.
        for p in x['cells']:
            if tuple(p) in cells:groups.setdefault(tuple(p),[]).append((code,'feature'))
        rows.extend(wrap(f'{code} · {x["label"]} · {x["tag"]} · celle {coordinates} · ultima osservazione',max(32,int((w-64)/6))))
    for i,x in enumerate(v.get('actors',[]),1):
        if 'height_tag' in x:entry(x['at'],f'T{i}',f'{x["label"]}: quota {x["height_tag"]}', 'actor')
    # Preserve the room label without overwriting an altitude label.
    anchors={tuple(r['anchor']):r['label'] for r in v['rooms']} if o['labels'] else {}
    for p,rname in sorted(anchors.items()):
        x=32+(p[0]-ox)*k;y=72+(p[1]-oy)*k
        txt(x+k-4,y+12,rname,10,ink,'end')
    # Compact map tags; index disambiguates overlapping annotations. No extra geometry revealed.
    for p,items in sorted(groups.items()):
        x=32+(p[0]-ox)*k;y=72+(p[1]-oy)*k
        code=items[0][0] if len(items)==1 else items[0][0]+'+';desc=' / '.join(t[0] for t in items)
        # Physical altitude directly on map when isolated; otherwise stable reference + index.
        available=k-4-(24 if p in anchors else 0)
        if len(items)==1:
            kind=items[0][1];num=int(code[1:])-1
            val=v['elevations'][num]['tag'] if kind=='height' else v['environment'][num]['tag'] if kind=='feature' else v['actors'][num]['height_tag']
            candidate=val if kind=='height' else code+' '+val
            if len(candidate)*5.8+6<=available:code=candidate
        if len(code)*5.8+6>available:code='+' if len(items)>1 else code[:2]
        width=min(available,max(16,len(code)*5.8+6));g=add('g',{});ET.SubElement(g,tag('title')).text=desc
        ET.SubElement(g,tag('rect'),{'x':str(x+2),'y':str(y+2),'width':str(width),'height':'14','rx':'3','fill':accent})
        ET.SubElement(g,tag('text'),{'x':str(x+5),'y':str(y+12),'font-size':'10','font-family':'sans-serif','fill':'#fff'}).text=code
    if rows:
        new_h=h+70+16*len(rows)
        if new_h>24000:raise ValueError('indice troppo esteso: usa vista testuale')
        root.set('viewBox',f'0 0 {w:g} {new_h:g}');root[2].set('height',f'{new_h:g}')
        txt(32,h+18,'ALTIMETRIA E AMBIENTE · quote rispetto al livello zero',12)
        txt(32,h+35,'Q quota del suolo · E elemento · T segnalino · + più riferimenti nella cella',10)
        for i,line in enumerate(rows):txt(32,h+53+16*i,line,11)
    return ET.tostring(root,encoding='unicode')
