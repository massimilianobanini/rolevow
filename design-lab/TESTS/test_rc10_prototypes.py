"""Twelve independently specified mechanical slices. Not full games or human playtests."""
import unittest, copy
import project_io as p, rule_engine as r
from test_rule_engine import fixture, op, ref

def state(k):return ref('state.'+k)
def inp(k):return ref('input.'+k)
def bounds(a,b,x):return {'min':a,'max':b,'initial':x}
def action(effects,guards=(),inputs=None):return {'rule':'a','inputs':inputs or {},'guards':list(guards),'effects':[{'field':k,'expr':v} for k,v in effects.items()]}
def add(k,n):return op('add',state(k),n)
def sub(k,n):return op('sub',state(k),n)
def ge(k,n):return op('ge',state(k),n)
def eq(k,n):return op('eq',state(k),n)
def lt(k,n):return op('lt',state(k),n)
class PrototypeSlices(unittest.TestCase):
 def exercise(self,name,fields,actions,steps,blocked=None):
  q,_=fixture();q['title']=name;q['decisions'][0]['text']='Fixture sintetica: solo la procedura esplicitata nel test, non il gioco completo.'
  s={'format':'DL-RULES-1','approved_sha256':r.decision_hash(q),'fields':fields,'derived':[],'actions':actions}
  q=r.install(q,s,consent=True);ck=r.start(q,'prova');original=p.canonical(q)
  for i,(a,args,expected) in enumerate(steps):
   ck=r.step(q,ck,'e'+str(i),a,args,expected_count=i);self.assertEqual(ck['state'],expected)
  if blocked:
   a,args=blocked;before=p.canonical(ck);self.assertRaises(p.Invalid,r.step,q,ck,'blocked',a,args,expected_count=len(steps));self.assertEqual(p.canonical(ck),before)
  self.assertEqual(p.canonical(q),original)
  loaded=p.read_zip(p.make_zip(r.save_trial(q,ck)));record=next(x for x in loaded['sections']['playtest'] if x['id']=='dl-trial-prova');self.assertEqual(r.replay(loaded,p.parse(record['content'].encode()))[1],ck['state'])
 def test_01_fantasy_attack(self):
  self.exercise('Le torri di sale',{'energia':bounds(0,3,3),'guardiano':bounds(0,2,2)},{'colpisci':action({'energia':sub('energia',1),'guardiano':sub('guardiano',1)},[ge('energia',1),ge('guardiano',1)])},[('colpisci',{}, {'energia':2,'guardiano':1}),('colpisci',{}, {'energia':1,'guardiano':0})],('colpisci',{}))
 def test_02_horror_roll(self):
  # Both success and failure branches of a single operator; turns and party not modeled.
  self.exercise('Ultima frequenza',{'calma':bounds(0,2,2),'progresso':bounds(0,2,0)},{'trasmetti':action({'calma':sub('calma',op('lt',inp('dado'),4)),'progresso':add('progresso',op('ge',inp('dado'),4))},[ge('calma',1),lt('progresso',2)],{'dado':{'min':1,'max':6}})},[('trasmetti',{'dado':2},{'calma':1,'progresso':0}),('trasmetti',{'dado':6},{'calma':1,'progresso':1}),('trasmetti',{'dado':3},{'calma':0,'progresso':1})],('trasmetti',{'dado':6}))
 def test_03_investigation_clue(self):
  # Binary flags prevent counting the same essential clue twice.
  self.exercise('Archivio delle ombre',{'chiave':bounds(0,1,0),'registro':bounds(0,1,0)},{'ingresso':action({'chiave':1}),'registro':action({'registro':1})},[('ingresso',{}, {'chiave':1,'registro':0}),('ingresso',{}, {'chiave':1,'registro':0}),('registro',{}, {'chiave':1,'registro':1})])
 def test_04_comedy_pass(self):
  # For this fixture only: a pass advances turn without forcing a narrated object.
  self.exercise('La fiera delle invenzioni',{'turno':bounds(0,3,0),'oggetti':bounds(0,3,0)},{'inventa':action({'turno':add('turno',1),'oggetti':add('oggetti',1)},[lt('turno',3)]),'passo':action({'turno':add('turno',1)},[lt('turno',3)])},[('inventa',{}, {'turno':1,'oggetti':1}),('passo',{}, {'turno':2,'oggetti':1})])
 def test_05_scifi_diagnosis(self):
  self.exercise('Orbita interrotta',{'energia':bounds(0,5,5),'riparazioni':bounds(0,2,0),'diagnosi':bounds(0,1,0)},{'diagnosi':action({'energia':sub('energia',1),'diagnosi':1},[ge('energia',1),eq('diagnosi',0)]),'ripara':action({'energia':sub('energia',op('mul',2,op('sub',1,state('diagnosi')))),'riparazioni':add('riparazioni',1),'diagnosi':0},[op('ge',state('energia'),op('mul',2,op('sub',1,state('diagnosi')))),lt('riparazioni',2)])},[('diagnosi',{}, {'energia':4,'riparazioni':0,'diagnosi':1}),('ripara',{}, {'energia':4,'riparazioni':1,'diagnosi':0}),('ripara',{}, {'energia':2,'riparazioni':2,'diagnosi':0})],('ripara',{}))
 def test_06_survival(self):
  self.exercise('Il faro delle cento notti',{'scorte':bounds(0,6,6),'luce':bounds(0,6,0)},{'luce':action({'scorte':sub('scorte',inp('costo')),'luce':add('luce',inp('costo'))},[op('ge',state('scorte'),inp('costo'))],{'costo':{'min':1,'max':3}})},[('luce',{'costo':3},{'scorte':3,'luce':3}),('luce',{'costo':3},{'scorte':0,'luce':6})],('luce',{'costo':1}))
 def test_07_political_distinct_votes(self):
  self.exercise('Il consiglio delle tre isole',{'a':bounds(0,1,0),'b':bounds(0,1,0),'c':bounds(0,1,0)},{'vota_a':action({'a':1},[eq('a',0)]),'vota_b':action({'b':1},[eq('b',0)]),'vota_c':action({'c':1},[eq('c',0)])},[('vota_a',{}, {'a':1,'b':0,'c':0}),('vota_b',{}, {'a':1,'b':1,'c':0})],('vota_a',{}))
 def test_08_diceless_cost(self):
  self.exercise('Il ponte dei debiti',{'promesse':bounds(0,3,3),'ostacoli':bounds(0,2,0)},{'paga':action({'promesse':sub('promesse',1),'ostacoli':add('ostacoli',1)},[ge('promesse',1),lt('ostacoli',2)]),'consenso':action({'ostacoli':add('ostacoli',1)},[lt('ostacoli',2),op('eq',inp('accetta'),1)],{'accetta':{'min':0,'max':1}})},[('paga',{}, {'promesse':2,'ostacoli':1}),('consenso',{'accetta':1},{'promesse':2,'ostacoli':2})],('paga',{}))
 def test_09_gmless_rotation(self):
  self.exercise('Stazioni alla deriva',{'scene':bounds(0,4,0),'narratore':bounds(0,2,0)},{'fine':action({'scene':add('scene',1),'narratore':op('mul',op('add',state('narratore'),1),op('lt',state('narratore'),2))},[lt('scene',4)])},[('fine',{}, {'scene':1,'narratore':1}),('fine',{}, {'scene':2,'narratore':2}),('fine',{}, {'scene':3,'narratore':0}),('fine',{}, {'scene':4,'narratore':1})],('fine',{}))
 def test_10_cards_without_replacement(self):
  self.exercise('Posta dei venti',{'vento':bounds(0,2,2),'calma':bounds(0,2,2),'punti':bounds(0,4,0)},{'vento':action({'vento':sub('vento',1),'punti':add('punti',2)},[ge('vento',1)]),'calma':action({'calma':sub('calma',1)},[ge('calma',1)])},[('vento',{}, {'vento':1,'calma':2,'punti':2}),('vento',{}, {'vento':0,'calma':2,'punti':4})],('vento',{}))
 def test_11_economy(self):
  self.exercise('Officina del quartiere',{'monete':bounds(0,20,4),'materiali':bounds(0,5,2),'oggetti':bounds(0,5,0)},{'costruisci':action({'materiali':sub('materiali',1),'oggetti':add('oggetti',1)},[ge('materiali',1)]),'vendi':action({'oggetti':sub('oggetti',1),'monete':add('monete',3)},[ge('oggetti',1)]),'compra':action({'monete':sub('monete',2),'materiali':add('materiali',1)},[ge('monete',2)])},[('costruisci',{}, {'monete':4,'materiali':1,'oggetti':1}),('vendi',{}, {'monete':7,'materiali':1,'oggetti':0})],('vendi',{}))
 def test_12_minimalist_stop(self):
  self.exercise('Una lettera mai spedita',{'scambi':bounds(0,6,0),'stop':bounds(0,1,0)},{'scambio':action({'scambi':add('scambi',1)},[eq('stop',0),lt('scambi',6)]),'stop':action({'stop':1})},[('scambio',{}, {'scambi':1,'stop':0}),('stop',{}, {'scambi':1,'stop':1})],('scambio',{}))
