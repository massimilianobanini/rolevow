"""Accessible, deterministic, player-only SVG. No state changes or external assets."""
from html import escape
from collections import defaultdict
from textwrap import wrap

def xmltext(v):
    return escape(''.join(c for c in str(v) if ord(c) in (9,10,13) or 32<=ord(c)<=0xD7FF or 0xE000<=ord(c)<=0xFFFD or 0x10000<=ord(c)<=0x10FFFF))

def options(a):
    size=a.get('cell_px',48);theme=a.get('theme','light');grid=a.get('grid',True);trail=a.get('trail',False);labels=a.get('labels',True)
    if type(size) is not int or not 44<=size<=96 or theme not in ('light','dark','contrast') or any(type(v) is not bool for v in (grid,trail,labels)):raise ValueError('opzioni grafiche')
    return {'size':size,'theme':theme,'grid':grid,'trail':trail,'labels':labels}

def render(v,o):
    k=o['size'];cells={tuple(c) for r in v['rooms'] for c in r['cells']};xs=[p[0] for p in cells];ys=[p[1] for p in cells];ox=min(xs);oy=min(ys)
    pad=32;top=72;w=max(420,(max(xs)-ox+1)*k+2*pad);mh=(max(ys)-oy+1)*k;
    index=[]
    for r in v["rooms"]:index.extend(wrap(r["label"]+" — "+r["kind"],56) or [r["label"]])
    kinds={'ally':'alleato','enemy':'nemico','object':'oggetto','hazard':'pericolo','cover':'riparo','objective':'obiettivo','landmark':'riferimento','trap':'trappola','loot':'bottino','note':'nota'}
    for i,m in enumerate(v["markers"]+v["notes"],1):index.extend(wrap(f"{i}. {m['label']} ({kinds[m.get('kind','note')]}, x{m['at'][0]}, y{m['at'][1]})",56) or [str(i)])
    for i,m in enumerate(v.get('actors',[]),1):index.extend(wrap(f"T{i}. {m['label']} — {m['status']} ({'proprio' if m['owned'] else 'ultima osservazione'}, x{m['at'][0]}, y{m['at'][1]})",56) or [str(i)])
    h=top+mh+122+16*len(index)
    if max(w,h)>24000 or len(cells)>20000:raise ValueError('mappa troppo estesa: usa vista testuale')
    pal={'light':('#f5f2e9','#fffdf7','#cde9d7','#1b2633','#617083'),'dark':('#16222f','#344355','#234d41','#f4f6f7','#9baab8'),'contrast':('#fff','#fff','#fef08a','#000','#333')};bg,room,active,ink,line=pal[o['theme']]
    center=lambda p:(pad+(p[0]-ox+.5)*k,top+(p[1]-oy+.5)*k)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="maptitle mapdesc">',f'<title id="maptitle">Dungeon, piano {v["floor"]}</title>',f'<desc id="mapdesc">{len(v["rooms"])} stanze note. Piano {v["floor"]}. Simboli e legenda; posizioni dei marker secondo ultima osservazione.</desc>',f'<rect width="{w}" height="{h}" rx="8" fill="{bg}"/>']
    def txt(x,y,t,size=12,color=None,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color or ink}" text-anchor="{anchor}">{xmltext(t)}</text>')
    txt(pad,24,f'PIANO {v["floor"]} · {len(v["rooms"])} ambienti noti',16);txt(pad,43,f'1 cella = {v["scale"]["units_per_cell"]} {v["scale"]["unit"]} · N in alto',11)
    for xx in sorted(set(xs)):
        x,_=center((xx,oy,v['floor']));txt(x,top-5,str(xx),10,ink,'middle')
    for yy in sorted(set(ys)):
        _,y=center((ox,yy,v['floor']));txt(pad-5,y+4,str(yy),10,ink,'end')
    for r in v['rooms']:
        rc={tuple(c) for c in r['cells']}
        for p in sorted(rc):
            x,y=center(p);x-=k/2;y-=k/2
            out.append(f'<rect x="{x}" y="{y}" width="{k}" height="{k}" fill="{active if r["current"] else room}" stroke="{line if o["grid"] else (active if r["current"] else room)}" stroke-width="0.6"/>')
            for dx,dy,x1,y1,x2,y2 in ((-1,0,x,y,x,y+k),(1,0,x+k,y,x+k,y+k),(0,-1,x,y,x+k,y),(0,1,x,y+k,x+k,y+k)):
                if (p[0]+dx,p[1]+dy,p[2]) not in rc:out.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{ink}" stroke-width="2.5"/>')
    if o['trail']:
        for seg in v['trail_segments']:
            if len(seg)>1:out.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in map(center,seg))+'" fill="none" stroke="#0891b2" stroke-width="2" stroke-dasharray="3 4"/>')
    route=v.get('route')
    if route:
        seg=[]
        for p in route['cells']+[None]:
            if p is not None and p[2]==v['floor']:seg.append(p);continue
            if len(seg)>1:out.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in map(center,seg))+'" fill="none" stroke="#2563eb" stroke-width="3" stroke-dasharray="5 4"/>')
            seg=[]
    for t in v['terrain']:
        x,y=center(t['at']);txt(x,y+k*.27,'×' if t['blocked'] else '~' if t['cost']>1 else '·',16,ink,'middle')
    for d in v['doors']:
        x,y=center(d['at']);dx,dy,dz=d['direction'];color={'locked':'#b45309','closed':'#b91c1c','open':'#047857','unknown':line}[d['state']]
        if dz:txt(x,y-k*.16,'S+' if dz>0 else 'S-' ,18,color,'middle');continue
        x+=dx*k/2;y+=dy*k/2;delta=k*.21
        dash = 'stroke-dasharray="3 2"' if d["memory"] else ""
        out.append(f'<path d="M{x-dy*delta} {y-dx*delta} L{x+dy*delta} {y+dx*delta}" stroke="{color}" stroke-width="5" {dash}/>')
        txt(x-dx*k*.20+dy*k*.25,y-dy*k*.20+dx*k*.25+4,{'locked':'L','closed':'C','open':'A','unknown':'?'}[d['state']],10,ink,'middle')
    if o['labels']:
        for r in v['rooms']:
            x,y=center(r['anchor']);txt(x,y-k*.28,r['label'],11,ink,'middle')
    grouped=defaultdict(list)
    for i,m in enumerate(v['markers']+v['notes'],1):grouped[tuple(m['at'])].append({**m,'kind':m.get('kind','note'),'number':i})
    glyph={'ally':'+','enemy':'!','object':'o','hazard':'!','cover':'#','objective':'*','landmark':'i','trap':'!','loot':'$','note':'N'}
    for p,items in sorted(grouped.items()):
        x,y=center(p);x-=k*.27;y+=k*.24;label=' / '.join(i['label'] for i in items)
        out.append(f'<g><title>{xmltext(label)}</title><circle cx="{x}" cy="{y}" r="8" fill="#7c3aed"/>');txt(x,y+4,'+' if len(items)>1 else str(items[0]['number']) if items[0]['number']<10 else glyph[items[0]['kind']],11,'white','middle');out.append('</g>')
    actor_groups=defaultdict(list)
    for i,m in enumerate(v.get('actors',[]),1):actor_groups[tuple(m['at'])].append((i,m))
    for p,items in sorted(actor_groups.items()):
        x,y=center(p);x+=k*.27;y+=k*.24;i,m=items[0];color='#047857' if m['owned'] else '#b45309'
        out.append(f'<g><title>{xmltext(" / ".join(item[1]["label"] for item in items))}</title><rect x="{x-9}" y="{y-8}" width="18" height="16" rx="4" fill="{color}"/>');txt(x,y+3,'T+' if len(items)>1 else 'T'+str(i) if i<10 else 'T',9,'white','middle');out.append('</g>')
    if v['position'] is not None:
        x,y=center(v['position']);out.append(f'<circle cx="{x}" cy="{y}" r="{max(5,k*.15)}" fill="#2563eb" stroke="white" stroke-width="2"/>');txt(x,y+4,'P',10,'white','middle')
    y=top+mh+22
    txt(pad,y,'P gruppo · L chiusa a chiave · C chiusa · A aperta · ? incerta',10);txt(pad,y+15,'S+/S- scale · viola: indicatori · × ostacolo · ~ terreno',10);txt(pad,y+30,'Tratteggi: memoria o percorso proposto, non movimento.',10)
    txt(pad,y+45,'T segnalino individuale; verde proprio, ocra osservato.',10)
    txt(pad,y+64,'INDICE DEL PIANO (marker: ultima osservazione)',11)
    for i,line_text in enumerate(index):txt(pad,y+80+i*16,line_text,11)
    out.append('</svg>');return '\n'.join(out)
