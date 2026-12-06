import copy, json, pathlib, sys, tempfile, unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design-lab'/'TOOLS'))
import project_io as io
import rule_engine as r

def ref(x):return {'ref':x}
def op(name,*args):return {'op':name,'args':list(args)}
def fixture():
    from test_project_io import current
    p=current()
    p['decisions'][0]['text']='Ogni luce consuma scorte pari alla potenza; si può agire soltanto con scorte sufficienti. Il limite è 6. Il margine di luce è due volte le scorte.'
    spec={'format':'DL-RULES-1','approved_sha256':r.decision_hash(p),'fields':{'scorte':{'min':0,'max':6,'initial':6},'luce':{'min':0,'max':6,'initial':0}},'derived':[{'id':'margine','rule':'a','expr':op('mul',ref('state.scorte'),2)}],'actions':{'accendi':{'rule':'a','inputs':{'potenza':{'min':1,'max':3}},'guards':[op('ge',ref('state.scorte'),ref('input.potenza'))],'effects':[{'field':'scorte','expr':op('sub',ref('state.scorte'),ref('input.potenza'))},{'field':'luce','expr':op('add',ref('state.luce'),ref('input.potenza'))}]}}}
    return p,spec
class Engine(unittest.TestCase):
    def setUp(self):
        self.p,self.s=fixture();self.q=r.install(self.p,self.s,consent=True);self.c=r.start(self.q,'notte')
    def go(self,c=None,n=2,event='e1',count=0):return r.step(self.q,c or self.c,event,'accendi',{'potenza':n},expected_count=count)
    def invalid_spec(self,fn):
        s=copy.deepcopy(self.s);fn(s)
        with self.assertRaises(r.Invalid):r.install(self.p,s,consent=True)
    def test_consent(self):
        with self.assertRaises(r.Invalid):r.install(self.p,self.s)
    def test_frozen_play(self):
        p=copy.deepcopy(self.p);p['mode']='PLAY'
        with self.assertRaises(r.Invalid):r.install(p,self.s,consent=True)
    def test_install_original_unchanged(self):
        self.assertEqual(self.p['sections']['materials'],[]);self.assertEqual(self.q['revision'],self.p['revision']+1);self.assertNotEqual(self.q['rules_version'],self.p['rules_version'])
    def test_reinstall_noop(self):self.assertEqual(r.install(self.q,self.s,consent=True),self.q)
    def test_approval_binding(self):self.invalid_spec(lambda s:s.update(approved_sha256='0'*64))
    def test_unapproved_action(self):self.invalid_spec(lambda s:s['actions']['accendi'].update(rule='b'))
    def test_unapproved_derived(self):self.invalid_spec(lambda s:s['derived'][0].update(rule='b'))
    def test_bad_field_bounds(self):self.invalid_spec(lambda s:s['fields']['scorte'].update(min=7))
    def test_bad_initial(self):self.invalid_spec(lambda s:s['fields']['scorte'].update(initial=-1))
    def test_bool_rejected(self):self.invalid_spec(lambda s:s['fields']['scorte'].update(initial=True))
    def test_float_rejected(self):self.invalid_spec(lambda s:s['fields']['scorte'].update(initial=1.5))
    def test_unknown_reference(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=ref('state.missing')))
    def test_derived_self_cycle(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=ref('derived.margine')))
    def test_duplicate_derived(self):self.invalid_spec(lambda s:s['derived'].append(copy.deepcopy(s['derived'][0])))
    def test_bad_op(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=op('exec',1,2)))
    def test_bad_arity(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=op('add',1)))
    def test_zero_initial(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=op('floor_div',1,0)))
    def test_overflow_initial(self):self.invalid_spec(lambda s:s['derived'][0].update(expr=op('mul',10**9,10**9)))
    def test_deep_expression(self):
        expr=1
        for _ in range(14):expr=op('add',expr,1)
        self.invalid_spec(lambda s:s['derived'][0].update(expr=expr))
    def test_unknown_effect(self):self.invalid_spec(lambda s:s['actions']['accendi']['effects'][0].update(field='x'))
    def test_duplicate_effect(self):self.invalid_spec(lambda s:s['actions']['accendi']['effects'].append(copy.deepcopy(s['actions']['accendi']['effects'][0])))
    def test_start(self):self.assertEqual(self.c['state'],{'scorte':6,'luce':0})
    def test_step(self):self.assertEqual(self.go()['state'],{'scorte':4,'luce':2});self.assertEqual(self.c['state']['scorte'],6)
    def test_missing_input(self):
        with self.assertRaises(r.Invalid):r.step(self.q,self.c,'e1','accendi',{},expected_count=0)
    def test_extra_input(self):
        with self.assertRaises(r.Invalid):r.step(self.q,self.c,'e1','accendi',{'potenza':1,'extra':1},expected_count=0)
    def test_out_of_bounds_input(self):
        for n in (0,4,True,1.0):
            with self.subTest(n=n),self.assertRaises(r.Invalid):self.go(n=n)
    def test_guard_and_rollback(self):
        c=self.go(n=3);d=self.go(c,n=3,event='e2',count=1);before=copy.deepcopy(d)
        with self.assertRaises(r.Invalid):self.go(d,n=1,event='e3',count=2)
        self.assertEqual(d,before)
    def test_retry(self):
        c=self.go();self.assertEqual(self.go(c),c)
    def test_retry_changed_payload(self):
        with self.assertRaises(r.Invalid):self.go(self.go(),n=1)
    def test_stale(self):
        with self.assertRaises(r.Invalid):self.go(self.go(),event='e2')
    def test_unknown_action(self):
        with self.assertRaises(r.Invalid):r.step(self.q,self.c,'e1','non_esiste',{},expected_count=0)
    def test_tampered_state(self):
        c=self.go();c['state']['scorte']=6
        with self.assertRaises(r.Invalid):r.replay(self.q,c)
    def test_tampered_event(self):
        c=self.go();c['events'][0]['inputs']['potenza']=1
        with self.assertRaises(r.Invalid):r.replay(self.q,c)
    def test_duplicate_event(self):
        c=self.go();c['events'].append(c['events'][0])
        with self.assertRaises(r.Invalid):r.replay(self.q,c)
    def test_other_project(self):
        with self.assertRaises(r.Invalid):r.replay(io.fork(self.q,new_id='altro'),self.c)
    def test_fork_spec(self):self.assertEqual(r.start(io.fork(self.q,new_id='altro'),'new')['state'],self.c['state'])
    def test_changed_approved_rule(self):
        q=copy.deepcopy(self.q);q['decisions'][0]['text']='Regola differente'
        with self.assertRaises(r.Invalid):r.start(q,'new')
    def test_changed_version(self):
        q=copy.deepcopy(self.q);q['rules_version']='9.0.0'
        with self.assertRaises(r.Invalid):r.replay(q,self.c)
    def test_proposed_change_not_binding(self):
        q=copy.deepcopy(self.q);q['decisions'][1]['text']='Nuova proposta';self.assertEqual(r.start(q,'new')['state'],self.c['state'])
    def test_snapshot_effects(self):
        s=copy.deepcopy(self.s);s['actions']['accendi']['effects'][1]['expr']=ref('state.scorte');q=r.install(self.p,s,consent=True)
        c=r.step(q,r.start(q,'x'),'e1','accendi',{'potenza':1},expected_count=0);self.assertEqual(c['state'],{'scorte':5,'luce':6})
    def test_failed_effect_atomic(self):
        s=copy.deepcopy(self.s);s['actions']['accendi']['effects'][1]['expr']=7;q=r.install(self.p,s,consent=True);c=r.start(q,'x');before=copy.deepcopy(c)
        with self.assertRaises(r.Invalid):r.step(q,c,'e1','accendi',{'potenza':1},expected_count=0)
        self.assertEqual(c,before)
    def test_failed_derived_atomic(self):
        s=copy.deepcopy(self.s);s['derived'][0]['expr']=op('floor_div',1,ref('state.scorte'));q=r.install(self.p,s,consent=True);c=r.start(q,'x');c=r.step(q,c,'e1','accendi',{'potenza':3},expected_count=0)
        with self.assertRaises(r.Invalid):r.step(q,c,'e2','accendi',{'potenza':3},expected_count=1)
        self.assertEqual(c['state']['scorte'],3)
    def test_save_trial_isolated(self):
        q=r.save_trial(self.q,self.go());self.assertEqual(q['sections']['campaign'],self.q['sections']['campaign']);self.assertEqual(q['decisions'],self.q['decisions']);self.assertEqual(q['rules_version'],self.q['rules_version'])
    def test_save_trial_retry(self):
        c=self.go();q=r.save_trial(self.q,c);self.assertEqual(r.save_trial(q,c),q)
    def test_save_trial_divergence(self):
        q=r.save_trial(self.q,self.go(n=1))
        with self.assertRaises(r.Invalid):r.save_trial(q,self.go(n=2))
    def test_save_trial_older(self):
        q=r.save_trial(self.q,self.go());
        with self.assertRaises(r.Invalid):r.save_trial(q,self.c)
    def test_save_trial_extend(self):
        c=self.go();q=r.save_trial(self.q,c);d=self.go(c,n=1,event='e2',count=1);self.assertEqual(len(r.save_trial(q,d)['sections']['playtest']),1)
    def test_roundtrip_md_zip(self):
        c=self.go();q=r.save_trial(self.q,c)
        for raw,reader in ((io.make_md(q),io.read_md),(io.make_zip(q),io.read_zip)):
            recovered=reader(raw);self.assertEqual(recovered,q);stored=io.parse(recovered['sections']['playtest'][0]['content'].encode());self.assertEqual(r.replay(recovered,stored)[1],c['state'])
    def test_fork_drops_trial(self):self.assertEqual(io.fork(r.save_trial(self.q,self.go()))['sections']['playtest'],[])
    def test_floor_div(self):self.assertEqual(r.evaluate(op('floor_div',-3,2),{}),-2)
    def test_logic(self):
        for name,a,b,v in [('lt',1,2,1),('le',2,2,1),('eq',1,2,0),('gt',2,1,1),('ge',1,2,0),('and',1,0,0),('or',1,0,1),('min',1,2,1),('max',1,2,2),('add',1,2,3)]:
            with self.subTest(name=name):self.assertEqual(r.evaluate(op(name,a,b),{}),v)
        self.assertEqual(r.evaluate(op('not',0),{}),1)
        with self.assertRaises(r.Invalid):r.evaluate(op('not',2),{})
    def test_event_limit(self):
        s=copy.deepcopy(self.s);s['actions']['accendi']['effects']=[];s['actions']['accendi']['guards']=[];q=r.install(self.p,s,consent=True);c=r.start(q,'x');c['events']=[{'id':'e'+str(i),'action':'accendi','inputs':{'potenza':1}} for i in range(r.MAX_EVENTS)]
        with self.assertRaises(r.Invalid):r.step(q,c,'extra','accendi',{'potenza':1},expected_count=r.MAX_EVENTS)
if __name__=='__main__':unittest.main()
