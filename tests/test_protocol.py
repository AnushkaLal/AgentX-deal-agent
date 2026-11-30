import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from my_seller import Seller

class ProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ROOT / 'store.csv', encoding='utf-8') as f:
            import csv
            cls.store = {r['sku']: dict(r, price=int(r['price']), cost=int(r['cost']), stock=int(r['stock'])) for r in csv.DictReader(f)}
        with open(ROOT / 'policy.json', encoding='utf-8') as f:
            cls.policy = json.load(f)

    def test_store_schema(self):
        self.assertEqual(len(self.store), 100)
        self.assertTrue(all({'price','cost','stock','category'} <= set(v) for v in self.store.values()))

    def test_request_offer_schema(self):
        s = Seller(self.store, self.policy)
        s.start('x')
        sku = next(k for k,v in self.store.items() if v['stock'] > 0)
        r = s.respond({'round': 1, 'type': 'request', 'items': [{'sku': sku, 'qty': 1, 'unit_price': 1}], 'text': 'offer'})
        self.assertEqual(r['type'], 'offer')
        self.assertEqual(r['items'][0]['sku'], sku)
        self.assertIn('qty', r['items'][0])
        self.assertIn('unit_price', r['items'][0])

    def test_trajectory(self):
        s = Seller(self.store, self.policy)
        s.start('x')
        sku = next(k for k,v in self.store.items() if v['stock'] > 0)
        for rnd, price in [(1, 500), (2, 550), (3, 620)]:
            out = s.respond({'round': rnd, 'type': 'counter' if rnd > 1 else 'request', 'items': [{'sku': sku, 'qty': 1, 'unit_price': price},], 'text': ''})
        self.assertIn(out['type'], ('offer','walk_away','accept'))
        self.assertGreaterEqual(s._trajectory(s.state)['projected_next_bid'], 620)

if __name__ == '__main__':
    unittest.main()
