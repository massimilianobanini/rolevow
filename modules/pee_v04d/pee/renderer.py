"""Player-only single-floor SVG; never renders unknown rooms or hidden doors."""
from html import escape
from .spatial import footprint,known,point

def query(s,name,a):
    group=a['group'];g=s['groups'][group];ids=known(s,group);floor=a.get('floor',s['rooms'][g['room']]['slot'][2]);scale=a.get('scale',28)
    if type(floor) is not int or type(scale) is not int or not 12<=scale<=80:raise ValueError('parametri mappa')
    ids={r for r in ids if s['rooms'][r]['slot'][2]==floor}
    if not ids:raise ValueError('piano non conosciuto')
    cells={r:footprint(s,r) for r in ids};allcells=set().union(*cells.values());xs=[p[0] for p in allcells];ys=[p[1] for p in allcells];ox=min(xs)-1;oy=min(ys)-1
    w=(max(xs)-ox+2)*scale;h=(max(ys)-oy+2)*scale
    if max(w,h)>24000:raise ValueError('mappa troppo estesa')
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Piano conosciuto">',f'<rect width="{w}" height="{h}" fill="#182230"/>']
    center=lambda p:((p[0]-ox+.5)*scale,(p[1]-oy+.5)*scale)
    for r in sorted(ids):
        for p in sorted(cells[r]):
            x=(p[0]-ox)*scale;y=(p[1]-oy)*scale;fill='#c5d9c4' if r==g['room'] else '#f5f1e8'
            out.append(f'<rect x="{x}" y="{y}" width="{scale}" height="{scale}" fill="{fill}" stroke="#344054"/>')
    f=s.get('features',{})
    for did in sorted(g['known_doors']):
        d=s['doors'][did];pa,pb=f.get('portals',{}).get(did,[s['rooms'][d['a']]['slot'],s['rooms'][d['b']]['slot']]);pa,pb=tuple(pa),tuple(pb)
        for r,p,other,q in [(d['a'],pa,d['b'],pb),(d['b'],pb,d['a'],pa)]:
            if r not in ids:continue
            x,y=center(p)
            if p[2]!=q[2]:
                out.append(f'<text x="{x}" y="{y-6}" text-anchor="middle" font-size="10" fill="#8b4513">scala</text>');continue
            if other in ids and r==d['b']:continue
            xx,yy=center(q);xx=(x+xx)/2;yy=(y+yy)/2
            locked=g['door_observations'].get(did,False);color='#b45309' if locked else '#475569'
            out.append(f'<path d="M{x} {y} L{xx} {yy}" stroke="{color}" stroke-width="4"/>')
            if other in ids:
                x2,y2=center(q);out.append(f'<path d="M{xx} {yy} L{x2} {y2}" stroke="{color}" stroke-width="4"/>')
    for r in sorted(ids):
        x,y=center(s['rooms'][r]['slot']);out.append(f'<text x="{x}" y="{y+4}" font-size="10" text-anchor="middle" fill="#17202a">{escape(r)}</text>')
    out.append('</svg>');return '\n'.join(out)
