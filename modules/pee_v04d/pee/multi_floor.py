from .spatial import point,features,new_room,new_door,footprint,known

def mutate(s,op,a):
    source=a['room'];p=point(a.get('from',s['rooms'][source]['slot'])); direction=a['direction']
    if type(direction) is not int or direction not in (-1,1) or p not in footprint(s,source):raise ValueError('scala')
    q=point((p[0],p[1],p[2]+direction));dest=a.get('target')
    if dest is None:dest=new_room(s,q,a.get('kind','stanza'))
    elif q not in footprint(s,dest):raise ValueError('destinazione scala')
    did=new_door(s,source,dest,p,q,a.get('locked',False),a.get('secret',False))
    features(s).setdefault('stairs',[]).append(did)
    return {'room':dest,'door':did}

def query(s,name,a):
    group=a['group']; ids=known(s,group);g=s['groups'][group]
    return {'floors':sorted({s['rooms'][r]['slot'][2] for r in ids}),
            'stairs':[d for d in s.get('features',{}).get('stairs',[]) if d in g['known_doors']]}
