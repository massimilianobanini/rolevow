"""Read-only map glyphs for observed features, not exact orientation or mechanical footprints."""
from xml.etree import ElementTree as ET
NS='http://www.w3.org/2000/svg'
def t(n):return '{'+NS+'}'+n

def insert_symbols(root,v,k,ox,oy,theme):
    groups={}
    for i,feature in enumerate(v.get('environment',[]),1):
        for p in feature['cells']:groups.setdefault(tuple(p),[]).append((i,feature))
    if not groups:return
    children=list(root);room_rects=[i for i,n in enumerate(children) if n.tag==t('rect') and n.get('width')==str(k) and n.get('height')==str(k)]
    idx=max(room_rects)+1 if room_rects else 3
    while idx<len(children) and children[idx].tag==t('path') and children[idx].get('stroke-width')=='2.5':idx+=1
    from .feature_catalog import KINDS
    for p,items in sorted(groups.items()):
        # Up to three small side-by-side icons; the tag/index carries every feature.
        take=items[:3];size=min(30,k*.45,k*.78/len(take));cx=32+(p[0]-ox+.5)*k;cy=72+(p[1]-oy+.47)*k
        for j,(i,f) in enumerate(take):
            x=cx+(j-(len(take)-1)/2)*(size+2)-size/2;y=cy-size/2
            if f['kind'] in ('scala','scalinata','scala_a_pioli','rampa'):y+=k*.17
            group=ET.Element(t('g'),{'transform':f'translate({x:g} {y:g}) scale({size/24:g})','opacity':'.9'});ET.SubElement(group,t('title')).text='E'+str(i)+' '+f['label']
            color='#a5d8ff' if theme=='dark' else '#12658d';warm='#ffc078' if theme=='dark' else '#a63d11';neutral='#e2e8f0' if theme=='dark' else '#324b56';kind=f['kind'];cat=KINDS.get(kind,'custom')
            def elem(n,attrs):return ET.SubElement(group,t(n),{key:str(value) for key,value in attrs.items()})
            def path(d,c=neutral,sw=1.8):elem('path',{'d':d,'fill':'none','stroke':c,'stroke-width':sw,'stroke-linecap':'round','stroke-linejoin':'round'})
            def rect(x,y,w,h,fill='none',stroke=neutral):elem('rect',{'x':x,'y':y,'width':w,'height':h,'rx':2,'fill':fill,'stroke':stroke,'stroke-width':1.4})
            if kind in ('fiume','ruscello','cascata','lago','pozza','acqua_profonda','corrente','zona_allagata','sorgente'):
                for yy in (6,12,18):path(f'M2 {yy} Q6 {yy-4} 10 {yy} T18 {yy} T22 {yy}',color)
            elif kind in ('lava','fuoco','geyser','vapore','fumo','gas'):
                path('M7 22 C1 15 11 12 9 2 C16 8 14 12 18 14 C24 20 17 23 12 22 Z',warm)
            elif kind in ('ponte','passerella','ponte_levatoio'):
                path('M2 5 H22 M2 19 H22 M5 5 V19 M10 5 V19 M14 5 V19 M19 5 V19',warm,2)
            elif kind in ('scala','scalinata','scala_a_pioli','rampa'):
                path('M3 21 V16 H9 V10 H15 V4 H21 M3 3 H15 M12 0 L15 3 L12 6',neutral)
            elif kind in ('finestra','feritoia','grata'):
                rect(4,3,16,18,'none',color);path('M12 3 V21 M4 12 H20',color)
            elif kind in ('porta','portone','saracinesca','porta_segreta','passaggio_nascosto','botola','botola_segreta'):
                rect(5,2,14,20);path('M15 12 H17')
            elif kind in ('soppalco','balcone','terrazza','tetto'):
                rect(3,5,18,14);path('M3 9 H21 M6 9 V19 M12 9 V19 M18 9 V19')
            elif kind in ('fossato','crepaccio','pozzo','abisso','precipizio'):
                path('M3 4 L8 11 L5 20 M21 4 L16 11 L19 20',warm);path('M12 3 V19 M9 16 L12 19 L15 16',warm)
            elif cat=='entita':
                elem('circle',{'cx':12,'cy':12,'r':8,'fill':'none','stroke':warm,'stroke-width':1.7});path('M7 12 L12 7 L17 12 L12 17 Z',warm)
            elif cat=='pericoli':
                path('M12 2 L22 21 H2 Z',warm);path('M12 8 V14 M12 17 V18',warm)
            elif cat=='arredi' or cat=='custom':
                rect(5,5,14,14);path('M5 10 H19 M12 5 V19')
            else:
                path('M3 21 V7 L12 2 L21 7 V21 Z M9 21 V13 H15 V21')
            root.insert(idx,group);idx+=1
