import unittest
from guarantee.manual_gate_v11 import decide_v11

class GuaranteeV11Tests(unittest.TestCase):
    def test_candidate_policy(self):
        base = dict(action='QUALIFY', paid_count=0, unpaid_count=0,
                    net_cents=100, gross_cents=100, eligible=True, route=True,
                    duplicate=False, earlier=False, intake=True, quote=True,
                    reserved=False)
        cases = [
            ({}, 'QUALIFY_READY'),
            ({'paid_count':99, 'gross_cents':5000}, 'QUALIFY_READY'),
            ({'paid_count':99, 'unpaid_count':1}, 'STOP_CAP'),
            ({'paid_count':100}, 'STOP_CAP'),
            ({'paid_count':100, 'unpaid_count':1}, 'STOP_LEDGER'),
            ({'gross_cents':10001}, 'QUALIFY_READY'),
            ({'net_cents':99}, 'STOP_NET'),
            ({'gross_cents':99}, 'STOP_ROUTE_COST'),
            ({'duplicate':True}, 'STOP_DUPLICATE'),
            ({'earlier':True}, 'WAIT_FIFO'),
            ({'eligible':False}, 'STOP_ELIGIBILITY'),
            ({'route':False}, 'STOP_ROUTE'),
            ({'quote':False}, 'STOP_QUOTE'),
            ({'intake':False}, 'STOP_CLOSED'),
            ({'reserved':True}, 'STOP_ALREADY_QUALIFIED'),
            ({'paid_count':True}, 'STOP_BAD_INPUT'),
            ({'unpaid_count':-1}, 'STOP_BAD_INPUT'),
            ({'gross_cents':100.5}, 'STOP_BAD_INPUT'),
            ({'action':'PAY', 'reserved':True, 'unpaid_count':1,
              'paid_count':99, 'intake':False, 'gross_cents':3000}, 'PAY_READY'),
            ({'action':'PAY', 'reserved':True, 'unpaid_count':0}, 'STOP_NO_QUALIFICATION'),
            ({'action':'PAY', 'unpaid_count':1}, 'STOP_NO_QUALIFICATION'),
            ({'action':'PAY', 'reserved':True, 'unpaid_count':1,
              'duplicate':True}, 'STOP_DUPLICATE'),
            ({'action':'PAY', 'reserved':True, 'unpaid_count':1,
              'net_cents':98}, 'STOP_NET'),
        ]
        for n,(patch,expected) in enumerate(cases,1):
            with self.subTest(case=n):
                self.assertEqual(decide_v11(**(base|patch)),expected)

    def test_capacity_independent_of_fees(self):
        base = dict(action='QUALIFY', net_cents=100, eligible=True,
                    route=True, duplicate=False, earlier=False,
                    intake=True, quote=True)
        for count in range(101):
            for gross in (100, 101, 2001, 10001):
                self.assertEqual(decide_v11(**base, paid_count=count,
                                            unpaid_count=0, gross_cents=gross),
                                 'QUALIFY_READY' if count<100 else 'STOP_CAP')

if __name__ == '__main__':
    unittest.main()
