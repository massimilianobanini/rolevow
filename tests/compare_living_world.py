"""Cross-language local checkpoint/typed mechanics parity. Synthetic, not actual play."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
UPSTREAM='8ed072ce214519282445ee142dae423632ce8727'

def worker(root,operation,directory,cid=None):
    root=Path(root).resolve()
    for sub in ('modules/integrita','library','fast-master/TOOLS'):sys.path.insert(0,str(root/sub))
    from engine import Journal
    import checkpoint as cp, rules_lookup as rules, memory_view as mem, random_draw as draw
    ctx={'campaign':'synthetic','system':'system','edition':'edition1','scene':'Door','location':'Tower','fiction_time':'evening','notes':'private','pending':{'action_id':'a1','phase':'choice','owner':'one','decision':'waiting'}}
    kw={'event_id':'e1','roll_id':'roll1','actor':'A','sides':6,'count':2,'source':'OS_RANDOM','audience':['one'],'base':0,'authorized':True,'consent':True}
    if operation=='create':
        j=Journal('synthetic','system',{'A':{'owner':'one','label':'A','resources':{'hp':{'value':10,'max':10}}}},revision_lock='a'*40)
        with patch('engine.secrets.randbelow',side_effect=[0,5]):r=j.record_roll(**kw)
        v=cp.write_checkpoint(directory,j.snapshot(),ctx,authorized=True)
        return {'checkpoint_id':v['checkpoint_id'],'snapshot':j.snapshot(),'roll':r['roll']}
    if operation in ('resume','resume_reverse'):
        v=cp.load_checkpoint(directory,cid,authorized=True,expected_campaign='synthetic',expected_system='system',expected_edition='edition1',expected_revision_lock='a'*40)
        j=Journal.restore(v['snapshot']);before=j.snapshot()
        status='REPLAYED'
        with patch('engine.secrets.randbelow',side_effect=AssertionError('unexpected RNG')) as rng:
            try:r=j.record_roll(**kw)
            except ValueError as exc:
                if operation!='resume_reverse' or 'ID gia usato per una richiesta diversa' not in str(exc):raise
                # Current upstream Italian engine reconstructs the localized event reason.
                # Verify safe refusal, NOT successful bidirectional replay.
                status='BLOCKED_UPSTREAM_LOCALIZED_REASON';r={'roll':None}
            else:assert r['duplicate']
            rng.assert_not_called()
        assert j.snapshot()==before
        ctx['scene']='Next scene';ctx['pending']=None
        w=cp.write_checkpoint(directory,j.snapshot(),ctx,parent_id=cid,authorized=True)
        return {'checkpoint_id':w['checkpoint_id'],'snapshot':j.snapshot(),'roll':r['roll'],'chain':w['verified_chain_length'],'retry_status':status}
    if operation=='read':
        v=cp.load_checkpoint(directory,cid,authorized=True,expected_revision_lock='a'*40)
        return {'snapshot':v['snapshot'],'context':v['context'],'chain':v['verified_chain_length']}
    if operation=='mechanics':
        ed=rules.lookup('blades-in-the-dark')['edition']
        events=['score_obstacle','flashback_requested','action_roll_pending','resistance_pending','unknown_event']
        out=[]
        for event in events:
            r=rules.lookup_mechanics('blades-in-the-dark',event,expected_edition=ed,scope_confirmed=True)
            out.append((r['status'],[{k:x[k] for k in ('id','kind','events','owner','window','source','requires')} for x in r['records']]))
        contexts=[('score_obstacle',{'phase':'score','relevant':True,'beginner':True,'taught':False}),('score_obstacle',{'phase':'score','relevant':True,'beginner':True}),('score_obstacle',{'phase':'score','relevant':True,'beginner':False,'taught':True,'needs_help':True}),('flashback_requested',{'contradicts_established':True,'cost_confirmed':True,'player_consented':True}),('action_roll_pending',{'goal_confirmed':True,'action_confirmed':True,'position_confirmed':True,'effect_confirmed':True,'pool_confirmed':True,'push_bonus':True,'devils_bargain_bonus':True,'dice_source_confirmed':True}),('resistance_pending',{'already_resisted':True,'consequence_confirmed':True,'gm_adjudicated':True,'player_consented':True,'dice_source_confirmed':True})]
        windows=[]
        for e,c in contexts:
            r=rules.review_blades_window(e,c,expected_edition=ed,scope_confirmed=True);windows.append((r['status'],r['applied'],r['roll_generated'],[x['id'] for x in r['records']]))
        row=lambda id,kind,text,prov,au:dict(id=id,kind=kind,label=id,aliases=[],text=text,provenance=prov,audience=au,status='none',source='scene1')
        p={'campaign':'c','revision':'r1','records':[row('statement','statement','North','reported',['one']),row('truth','knowledge','South','confirmed',[]),row('decision','decision','Wait','confirmed',['one'])]}
        public=mem.query(p,campaign='c',revision='r1',viewer='one');private=mem.query(p,campaign='c',revision='r1',private_master=True)
        bad={'pool':['A','B'],'events':{'old':None}}
        with patch('random_draw.secrets.randbelow',side_effect=AssertionError('RNG must not execute')):
            try:draw.draw(bad,'new',1,authorized=True,consent=True)
            except ValueError:pass
            else:raise AssertionError('Accepted malformed historical receipt')
        return {'records':out,'windows':windows,'public':public,'private':private,'corrupt_receipt_rejected':True}
    raise ValueError('unknown operation')

def run_pair(upstream,role=ROOT):
    def run(root,op,directory,cid=None):
        cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',str(root),op,str(directory)]
        if cid:cmd.append(cid)
        return json.loads(subprocess.check_output(cmd,text=True,timeout=60))
    cases=[]
    with tempfile.TemporaryDirectory() as d:
        for first,second,tag in [(upstream,role,'IT→EN'),(role,upstream,'EN→IT')]:
            target=Path(d)/tag;target.mkdir();a=run(first,'create',target);b=run(second,'resume_reverse' if tag=='EN→IT' else 'resume',target,a['checkpoint_id']);c=run(first,'read',target,b['checkpoint_id'])
            assert a['snapshot']==b['snapshot']==c['snapshot'] and b['chain']==c['chain']==2 and c['context']['pending'] is None
            if b['retry_status']=='REPLAYED':assert a['roll']==b['roll']
            elif tag!='EN→IT':raise AssertionError('Unexpected blocked retry')
            cases.append({'direction':tag,'snapshot_unchanged':True,'retry_status':b['retry_status'],'chain':2,'rng_not_called':True})
        a=run(upstream,'mechanics',d);b=run(role,'mechanics',d);assert a==b,'Localized mechanical structure/projection differs'
    return {'cross_language_checkpoints':cases,'mechanics_event_cases':len(a['records']),'window_cases':len(a['windows']),'filtered_views_equal':True,'corrupt_receipt_rejected':True}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--upstream',type=Path);p.add_argument('--worker',nargs='+');a=p.parse_args()
    if a.worker:print(json.dumps(worker(*a.worker),ensure_ascii=False,sort_keys=True));sys.exit(0)
    if not a.upstream:p.error('--upstream required')
    sha=subprocess.check_output(['git','-C',str(a.upstream),'rev-parse','HEAD'],text=True).strip()
    if sha!=UPSTREAM:raise SystemExit('Incorrect upstream revision: '+sha)
    print(json.dumps(run_pair(a.upstream),ensure_ascii=False,indent=2))
