import csv,json,os,unittest
from my_seller import Seller
ROOT=os.path.dirname(os.path.dirname(__file__))
with open(os.path.join(ROOT,'store.csv'),newline='',encoding='utf-8') as f: STORE={r['sku']:dict(r,price=int(r['price']),cost=int(r['cost']),stock=int(r['stock'])) for r in csv.DictReader(f)}
with open(os.path.join(ROOT,'policy.json'),encoding='utf-8') as f: POLICY=json.load(f)
class TruthTests(unittest.TestCase):
    def test_no_unsupported_amounts(self):
        sku=next(k for k,v in STORE.items() if v['stock']>0)
        s=Seller(STORE,POLICY);s.start('z')
        r=s.respond({'round':1,'type':'request','items':[{'sku':sku,'qty':1,'unit_price':100}]})
        self.assertEqual(r['verification']['errors'],[])
