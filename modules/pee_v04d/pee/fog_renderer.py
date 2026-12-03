"""SVG only from projected cells. Shared layer and marker layout for every map mode."""
from math import cos,sin,pi,sqrt,ceil
from xml.etree import ElementTree as E
from collections import defaultdict
from .grid_profiles import center
from .ux_view import preferred_floor, visible_revision, actor_number, display_label


def draw(v,a,*,preview=None,show_effects=False):
    floor=a['floor'] if 'floor' in a else preferred_floor(v)
    cs=[c for c in v['cells'] if c['at'][2]==floor]
    pixel=a.get('cell_px',36)
    if type(pixel) is not int or not 12<=pixel<=100:raise ValueError('zoom')
    size=float(v['grid']['size_m']);scale=pixel/size;halfpx=pixel/2
    if 'focus' in a:
        from .spatial import point
        focus=point(a['focus']);radius=a.get('radius_cells',5)
        if type(radius) is not int or not 1<=radius<=50 or focus not in {tuple(c['at']) for c in cs}:raise ValueError('unknown view window')
        cs=[c for c in cs if max(abs(c['at'][0]-focus[0]),abs(c['at'][1]-focus[1]))<=radius]
    if not cs:raise ValueError('floor without observations')
    xy=[center(v['grid'],c['at']) for c in cs];ox=min(x for x,y in xy);oy=min(y for x,y in xy)
    w=(max(x for x,y in xy)-ox)*scale+2*(halfpx+32);h=(max(y for x,y in xy)-oy)*scale+2*(halfpx+32)
    if w>24000 or h>24000:raise ValueError('view too large: use a crop of known cells')
    root=E.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','viewBox':f'0 0 {w} {h}','role':'img','aria-label':f'Map of known cells, floor {floor}, revision {visible_revision(v)}'})
    def add(parent,t,**kw):return E.SubElement(parent,t,{('class' if k=='class_' else k.replace('_','-')):str(value) for k,value in kw.items()})
    def pos(q):
        x,y=center(v['grid'],q);return (halfpx+32+(x-ox)*scale,halfpx+32+(y-oy)*scale)
    def polygon(q):
        x,y=pos(q);k=v['grid']['kind']
        if k=='square':return [(x-halfpx,y-halfpx),(x+halfpx,y-halfpx),(x+halfpx,y+halfpx),(x-halfpx,y+halfpx)]
        theta=pi/6 if k=='hex_pointy' else 0;rad=pixel/sqrt(3)
        return [(x+rad*cos(theta+j*pi/3),y+rad*sin(theta+j*pi/3)) for j in range(6)]
    def points(q):return ' '.join(f'{x:.3f},{y:.3f}' for x,y in polygon(q))
    def title(parent,s):add(parent,'title').text=str(s)
    bg=add(root,'rect',width=w,height=h,fill='#18212c');k=v['grid']['kind'];known={tuple(c['at']) for c in cs}
    terrain=add(root,'g',class_='terrain-layer')
    for c in cs:
        q=c['at'];x,y=pos(q);fill='#e8dfcb' if c['visibility']!='memory' else '#64748b'
        if c['visibility']!='memory' and c.get('illumination')=='dim':fill='#b5ad99'
        if c['visibility']!='memory' and c.get('illumination')=='darkvision':fill='#a8a8b8'
        elem=(add(terrain,'rect',x=x-halfpx,y=y-halfpx,width=pixel,height=pixel,fill=fill,stroke='#475569',class_='grid-cell') if k=='square' else add(terrain,'polygon',points=points(q),fill=fill,stroke='#475569',class_='grid-cell'))
        elem.set('data-cell',','.join(map(str,q)));title(elem,f"{display_label(c.get('label','terrain'))} · {tuple(q)} · {c['z']/1000:+g} m")
        if c['visibility']=='memory':add(terrain,'path',d=f'M{x-5} {y+5} L{x+5} {y-5}',stroke='#f1f5f9',stroke_width=1.5,stroke_dasharray='2 2')
    # Only authorised, explicitly observed volumes and connections. Appearance is not passability.
    objects=add(root,'g',class_='object-layer');legend=[]
    for obj in v.get('volumes',[]):
        shown=[q for q in obj['cells'] if tuple(q) in known]
        if not shown:continue
        label=f"{display_label(obj.get('label','Element'))} · {obj['low']/1000:+g} → {obj['high']/1000:+g} m"
        for q in shown:
            elem=add(objects,'polygon',points=points(q),fill='#64748b',fill_opacity='.35',stroke='#334155',stroke_width=1.6,stroke_dasharray='3 2',class_='observed-volume');title(elem,label)
        legend.append(('#64748b',label))
    # Draw effects underneath barriers and actors; never recreate or renumber actor markers.
    colors=['#d97706','#2563eb','#9333ea','#0f766e'];areas=[]
    if preview is not None:areas.append((preview,colors[0],True))
    if show_effects:areas.extend((e,colors[(i+1)%len(colors)],False) for i,e in enumerate(v.get('effects',[])))
    layer=add(root,'g',class_='effect-layer',pointer_events='none')
    for area,color,is_preview in areas:
        shown=False
        for c in area['cells']:
            if tuple(c['at']) not in known:continue
            shown=True;add(layer,'polygon',points=points(c['at']),fill=color,fill_opacity='.18' if c['inclusion']=='uncertain' else '.30',stroke=color,stroke_width=1.4,stroke_dasharray='4 3' if c['inclusion']=='uncertain' else 'none',class_='effect-cell')
        if shown:
            label='Geometric preview (not an outcome)' if is_preview else display_label(area.get('label','Known effect'))
            if not is_preview and area.get('remaining_ticks_at_announcement') is not None:label+=f" · {area['remaining_ticks_at_announcement']} ticks at observation"
            legend.append((color,label))
    barriers=add(root,'g',class_='barrier-layer')
    for wall in v['walls']:
        p=tuple(wall['a']);q=tuple(x+y for x,y in zip(p,wall['direction']))
        if p not in known and q not in known:continue
        x,y=pos(p);X,Y=pos(q);dx,dy=X-x,Y-y;n=(dx*dx+dy*dy)**.5
        if not n:continue
        cx,cy=(x+X)/2,(y+Y)/2;half=halfpx if k=='square' else pixel/(2*sqrt(3));ux,uy=-dy/n*half,dx/n*half
        elem=add(barriers,'line',x1=cx-ux,y1=cy-uy,x2=cx+ux,y2=cy+uy,stroke='#16a34a' if wall['open'] else '#111827',stroke_width=3,stroke_dasharray='4 3' if wall['open'] else 'none',class_='observed-wall');title(elem,f"{display_label(wall['label'])} · {'open' if wall['open'] else 'closed / solid'}")
    for link in v.get('links',[]):
        p,q=tuple(link['a']),tuple(link['b'])
        # Link data is known at both ends; a crop may contain just one endpoint.
        for current,other,z,Z,depart in ((p,q,link['z1'],link['z2'],True),(q,p,link['z2'],link['z1'],False)):
            if current not in known:continue
            x,y=pos(current);dy=Z-z;sign='↑' if dy>0 else '↓' if dy<0 else '→'
            e=add(barriers,'text',x=x,y=y-halfpx*.46,fill='#0f172a',font_size=max(8,pixel*.38),font_weight='bold',text_anchor='middle',class_='observed-link');e.text=sign if depart else '↤';title(e,f"{'Departure toward' if depart else 'Arrival from'} {tuple(other)} · {link['mode']} · {Z/1000:+g} m · no implicit return")
    labels=add(root,'g',class_='label-layer')
    for c in cs:
        if c['z']:
            x,y=pos(c['at']);add(labels,'text',x=x,y=y+halfpx*.85,fill='#1c2530',font_size=9,text_anchor='middle').text=f"{c['z']/1000:+g} m"
    actors=add(root,'g',class_='actor-layer');anchors=defaultdict(list)
    for number,t in actor_number(v):
        p=tuple(t['at']);owned=t['visibility']=='owned';memory=t['visibility']=='memory';color='#2563eb' if owned else '#64748b' if memory else '#92400e'
        footprint=[(p[0]+dx,p[1]+dy,p[2]) for dx,dy in t['footprint']];visible=[q for q in footprint if q in known]
        if not visible:continue
        # Crop can intersect the footprint without including its anchor. Outline visible parts,
        # but do not move the anchor to a different cell or pretend it is on screen.
        if len(footprint)>1:
            for q in visible:
                outline=add(actors,'polygon',points=points(q),fill='none',stroke=color,stroke_width=2.2,stroke_dasharray='3 3' if memory else 'none',class_='actor-footprint',data_token=number);title(outline,f"Observed footprint: {number}. {t['label']}")
        legend.append((color,f"{number}. {t['label']} · {t['z']/1000:+g} m"+(' · last known position' if memory else '')))
        if p in known:anchors[p].append((number,t,color))
    for p,items in sorted(anchors.items()):
        x,y=pos(p);n=len(items)
        if n>8 or (pixel<24 and n>2):
            # A group marker avoids overprinting many stacked creatures; legend and table list each one.
            owned=any(t['visibility']=='owned' for _,t,_ in items);g=add(actors,'g',class_='owned-token' if owned else 'known-token',data_stack=n)
            g.set('data-stack-tokens',','.join(str(i) for i,_,_ in items));title(g,' · '.join(f"{i}. {t['label']} ({t['z']/1000:+g} m)" for i,t,_ in items));add(g,'circle',cx=x,cy=y,r=min(12,pixel*.39),fill='#334155',stroke='#fff',stroke_width=1.4);add(g,'text',x=x,y=y+3,fill='#fff',font_size=9,text_anchor='middle').text=f'×{n}';continue
        orbit=pixel*.27 if n>1 else 0;r=min(9,max(2.4,pixel*.28 if n==1 else min(pixel*.17,orbit*sin(pi/n)*.82)))
        for j,(number,t,color) in enumerate(items):
            X=x+orbit*cos(2*pi*j/n-pi/2);Y=y+orbit*sin(2*pi*j/n-pi/2);owned=t['visibility']=='owned';remembered=t['visibility']=='memory'
            g=add(actors,'g',class_='owned-token' if owned else 'known-token',data_token=number);title(g,f"{number}. {t['label']} · {t['z']/1000:+g} m")
            attrs={'stroke':'#fff','stroke_width':1.2,'fill':color}
            if owned:add(g,'circle',cx=X,cy=Y,r=r,**attrs)
            elif remembered:add(g,'rect',x=X-r,y=Y-r,width=2*r,height=2*r,stroke_dasharray='3 2',**attrs)
            else:add(g,'polygon',points=f'{X},{Y-r} {X+r},{Y} {X},{Y+r} {X-r},{Y}',**attrs)
            add(g,'text',x=X,y=Y+max(2,r*.33),fill='#fff',font_size=max(5,min(9,r*1.35)),text_anchor='middle').text=str(number)
            if t['z'] and n==1:add(g,'text',x=X+r+2,y=Y-r,fill='#fff',font_size=10).text=f"{t['z']/1000:+g} m"
    add(root,'text',x=12,y=16,fill='#fff',font_size=11).text='Last observation · dashed: remembered/uncertain'
    if preview is not None:
        add(root,'text',x=12,y=29,fill='#fff',font_size=10).text='Preview (not an outcome)'+(f' · elevation {preview["slice_m"]:+g} m' if preview.get('slice_m') is not None else '')
    if legend:
        new_w=max(w,300);cols=max(1,int(new_w//300));rows=ceil(len(legend)/cols);new_h=h+18+rows*18
        root.set('viewBox',f'0 0 {new_w} {new_h}');bg.set('width',str(new_w));bg.set('height',str(new_h))
        for n,(color,label) in enumerate(legend):
            x=12+(n%cols)*new_w/cols;y=h+6+(n//cols)*18
            add(root,'rect',x=x,y=y,width=10,height=10,fill=color,stroke='#fff',stroke_width=.6)
            limit=max(16,int((new_w/cols-28)/6));t=add(root,'text',x=x+16,y=y+9,fill='#fff',font_size=10);t.text=label if len(label)<=limit else label[:limit-1]+'…';title(t,label)
    return E.tostring(root,encoding='unicode')
