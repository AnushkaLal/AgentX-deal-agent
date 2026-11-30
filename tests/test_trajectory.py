import unittest, os
from my_seller import Seller
ROOT=os.path.dirname(os.path.dirname(__file__))
class TrajectoryTests(unittest.TestCase):
    def test_projection_is_used(self):
        s=Seller(os.path.join(ROOT,'store.csv'),os.path.join(ROOT,'policy.json'));s.start('x')
        # Same basket, increasing bids. We only assert that trajectory fields are exposed and coherent.
        for bid in [100,120,140]:
            r=s.respond({'negotiation_id':'x','type':'counter','items':[{'sku':'S001','qty':1,'unit_price':bid}]})
        t=r['trajectory']
        self.assertEqual(t['concession_velocity'],20)
        self.assertEqual(t['projected_next_bid'],165)
        self.assertIn(t['stance'],('converging','walk','hold','concede'))
if __name__=='__main__':unittest.main()
