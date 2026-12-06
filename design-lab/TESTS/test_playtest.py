import copy, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'design-lab'/'TOOLS'))
import playtest as t
import rule_engine as r
import project_io as io
from test_rule_engine import fixture, op, ref

def pred(k,expr):return {'id':k,'expr':expr}
def move(n,status,s,l,action='accendi'):return {'action':action,'inputs':{'potenza':n},'expect':{'status':status,'state':{'scorte':s,'luce':l}}}
def cases():return [{'id':'esaurimento','steps':[move(3,'ok',3,3),move(3,'ok',0,6),move(1,'blocked',0,6)]},{'id':'input','steps':[move(0,'invalid-input',6,0)]}]
def terminal():return [pred('fine',op('eq',ref('state.scorte'),0))]
def invariants():return [pred('somma',op('eq',op('add',ref('state.scorte'),ref('state.luce')),6))]
class Playtest(unittest.TestCase):
    def setUp(self):self.p,self.s=fixture();self.q=r.install(self.p,self.s,consent=True)
    def audit(self,**kw):return t.audit(self.q,**{'invariants':invariants(),'terminal':terminal(),**kw})
    def mod(self,fn):s=copy.deepcopy(self.s);fn(s);return r.install(self.p,s,consent=True)
    def test_regression_pass(self):self.assertEqual(t.regress(self.q,cases())['passed'],2)
    def test_read_only(self):
        q=copy.deepcopy(self.q);c=cases();old=copy.deepcopy(c);t.regress(self.q,c);self.audit();self.assertEqual(q,self.q);self.assertEqual(c,old)
    def test_first_failure(self):
        c=cases();c[0]['steps'][0]['expect']['state']['luce']=0;out=t.regress(self.q,c)['cases'][0];self.assertEqual(out['first_failure'],1);self.assertEqual(out['steps_executed'],1)
    def test_bad_expectation(self):
        c=cases();del c[0]['steps'][0]['expect']['state']['luce']
        with self.assertRaises(r.Invalid):t.regress(self.q,c)
    def test_duplicate_case(self):
        c=cases();c.append(c[0]);self.assertRaises(r.Invalid,t.regress,self.q,c)
    def test_empty_case(self):self.assertRaises(r.Invalid,t.regress,self.q,[{'id':'empty','steps':[]}])
    def test_input_rejection(self):self.assertEqual(t.call(self.s,r.initial(self.s),'accendi',{'potenza':True})[0],'invalid-input')
    def test_unknown_action(self):self.assertEqual(t.call(self.s,r.initial(self.s),'x',{})[0],'unknown-action')
    def test_guard_rejection(self):self.assertEqual(t.call(self.s,{'scorte':0,'luce':6},'accendi',{'potenza':1})[0],'blocked')
    def test_rule_error(self):
        s=copy.deepcopy(self.s);s['actions']['accendi']['guards']=[];self.assertEqual(t.call(s,{'scorte':0,'luce':6},'accendi',{'potenza':1})[0],'rule-error')
    def test_non_boolean_guard(self):
        s=copy.deepcopy(self.s);s['actions']['accendi']['guards']=[2];self.assertEqual(t.call(s,r.initial(s),'accendi',{'potenza':1})[0],'rule-error')
    def test_exact_faro(self):
        a=self.audit();self.assertEqual(a['states_seen'],7);self.assertEqual(a['attempts'],18);self.assertTrue(a['complete_within_formal_model']);self.assertEqual(a['findings'],[])
    def test_terminal_not_deadend(self):self.assertEqual(self.audit()['outcomes']['terminal-states'],1)
    def test_no_terminal_unclassified(self):self.assertIn('no-modeled-action',[x['kind'] for x in self.audit(terminal=[])['findings']])
    def test_deadend(self):
        a=self.audit(terminal=[pred('fine',op('eq',ref('state.scorte'),-1))]);self.assertIn('nonterminal-dead-end',[x['kind'] for x in a['findings']])
    def test_invariant(self):
        a=self.audit(invariants=[pred('scorte',op('ge',ref('state.scorte'),4))]);f=a['findings'][0];self.assertEqual(f['kind'],'invariant-violation');self.assertEqual(len(f['path']),1)
    def test_non_boolean_check(self):self.assertIn('invalid-check',[x['kind'] for x in self.audit(invariants=[pred('x',2)])['findings']])
    def test_invalid_terminal(self):self.assertFalse(self.audit(terminal=[pred('x',2)])['complete_within_formal_model'])
    def test_depth_limit(self):self.assertIn('depth',self.audit(depth=0)['limitations'])
    def test_state_limit(self):self.assertIn('state-budget',self.audit(max_states=1)['limitations'])
    def test_attempt_limit(self):self.assertIn('attempt-budget',self.audit(max_attempts=1)['limitations'])
    def test_no_false_deadend_budget(self):self.assertFalse(any('dead-end' in x['kind'] for x in self.audit(max_attempts=1)['findings']))
    def test_invalid_limits(self):self.assertRaises(r.Invalid,self.audit,max_attempts=20001)
    def test_input_sampling(self):
        q=self.mod(lambda s:s['actions']['accendi']['inputs']['potenza'].update(max=1000000));a=t.audit(q,invariants=invariants(),terminal=terminal());self.assertEqual(a['sampled_actions'],['accendi']);self.assertFalse(a['complete_within_formal_model'])
    def test_noop(self):
        q=self.mod(lambda s:s['actions']['accendi'].update(effects=[]));a=t.audit(q,invariants=[],terminal=[]);self.assertEqual(a['states_seen'],1);self.assertIn('no-state-change',[x['kind'] for x in a['findings']])
    def test_rule_failure_witness(self):
        q=self.mod(lambda s:s['actions']['accendi'].update(guards=[]));a=t.audit(q,invariants=[],terminal=[]);f=next(x for x in a['findings'] if x['kind']=='rule-error');self.assertIn('attempt',f)
    def test_bad_ref(self):self.assertRaises(r.Invalid,self.audit,invariants=[pred('x',ref('state.fake'))])
    def test_duplicate_pred(self):self.assertRaises(r.Invalid,self.audit,invariants=[pred('x',1),pred('x',0)])
    def test_compare_regression(self):
        q=self.mod(lambda s:s['actions']['accendi']['effects'][1].update(expr=0));a=t.compare(self.q,q,cases());self.assertEqual([x['change'] for x in a['changes']],['regression','unchanged-pass'])
    def test_compare_fix(self):
        q=self.mod(lambda s:s['actions']['accendi']['effects'][1].update(expr=0));self.assertEqual(t.compare(q,self.q,cases())['changes'][0]['change'],'fixed')
    def test_compare_unrelated(self):
        q=copy.deepcopy(self.q);q['project_id']='unrelated';self.assertRaises(r.Invalid,t.compare,self.q,q,cases())
    def test_compare_fork(self):self.assertEqual(t.compare(self.q,io.fork(self.q,new_id='variant'),cases())['changes'][0]['change'],'unchanged-pass')
    def test_fingerprint(self):self.assertEqual(t.regress(self.q,cases())['spec_sha256'],r.fingerprint(r.get_spec(self.q)))
    def test_reproducibility(self):self.assertEqual(self.audit(),self.audit())
    def test_witness_replay(self):
        a=self.audit(invariants=[pred('x',op('ge',ref('state.scorte'),4))]);f=a['findings'][0];s=r.initial(self.s)
        for step in f['path']:s=r.run_action(self.s,s,step['action'],step['inputs'])
        self.assertEqual(s,f['state'])
    def test_repeatable_cycle(self):
        def add_reverse(s):
            s['actions']['spegni']={'rule':'a','inputs':{'potenza':{'min':1,'max':3}},'guards':[op('ge',ref('state.luce'),ref('input.potenza'))],'effects':[{'field':'luce','expr':op('sub',ref('state.luce'),ref('input.potenza'))},{'field':'scorte','expr':op('add',ref('state.scorte'),ref('input.potenza'))}]}
        q=self.mod(add_reverse);a=t.audit(q,invariants=invariants(),terminal=[]);f=next(x for x in a['findings'] if x['kind']=='repeatable-state-cycle');s=r.initial(r.get_spec(q))
        for step in f['path']:s=r.run_action(r.get_spec(q),s,step['action'],step['inputs'])
        self.assertEqual(s,f['state'])
        for step in f['cycle']:s=r.run_action(r.get_spec(q),s,step['action'],step['inputs'])
        self.assertEqual(s,f['state'])
    def test_no_cycle_faro(self):self.assertNotIn('repeatable-state-cycle',[x['kind'] for x in self.audit()['findings']])
    def test_invalid_check_incomplete(self):self.assertFalse(self.audit(invariants=[pred('x',2)])['complete_within_formal_model'])
    def test_fork_lineage_exact(self):
        q=io.fork(self.q,new_id='variant');q['lineage']['sha256']='0'*64;self.assertRaises(r.Invalid,t.compare,self.q,q,cases())
if __name__=='__main__':unittest.main()
