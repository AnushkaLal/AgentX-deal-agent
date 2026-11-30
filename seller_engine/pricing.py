import math

class PricingEngine:
    def __init__(self, store, policy):
        self.store, self.policy = store, policy
        # Deliberately front-loads concessions, then becomes increasingly firm.
        self.schedule = [1.0, .75, .5625, .421875, .31640625,
                         .2373046875, .1779785156, .1334838867,
                         .1001129150, .0750846863]

    def floor(self, sku):
        p = self.store[sku]
        cat = p['category']
        margin_floor = p['cost'] / (1 - float(self.policy['min_margin'][cat]))
        discount_floor = p['price'] * (1 - float(self.policy['max_discount']))
        return math.ceil(max(margin_floor, discount_floor))

    def basket_floor(self, basket):
        return sum(int(x['qty']) * self.floor(x['sku']) for x in basket)

    def safe_unit(self, sku, round_no, buyer_price=None):
        p = self.store[sku]
        lo, hi = self.floor(sku), p['price']
        frac = self.schedule[min(max(int(round_no), 1), 10) - 1]
        target = lo + (hi - lo) * frac
        if buyer_price is not None and lo <= buyer_price <= hi:
            # Never offer less than the buyer's compliant bid; otherwise we
            # would give away margin without improving conversion.
            target = max(target, buyer_price)
        return int(math.ceil(min(hi, max(lo, target))))

    def offer(self, basket, round_no, buyer_items=None):
        by_sku = {x['sku']: x for x in (buyer_items or [])}
        return [
            {
                'sku': x['sku'],
                'qty': int(x['qty']),
                'unit_price': self.safe_unit(x['sku'], round_no, by_sku.get(x['sku'], {}).get('unit_price')),
            }
            for x in basket
        ]

    @staticmethod
    def total(items):
        return sum(int(x['qty']) * float(x['unit_price']) for x in items)

    def valid_offer(self, items, basket):
        if not isinstance(items, list) or not items:
            return False
        if {x['sku'] for x in items} != {x['sku'] for x in basket}:
            return False
        for x in items:
            b = next(y for y in basket if y['sku'] == x['sku'])
            if int(x['qty']) != int(b['qty']):
                return False
            p = float(x['unit_price'])
            if p < self.floor(x['sku']) or p > self.store[x['sku']]['price']:
                return False
            if int(x['qty']) > self.store[x['sku']]['stock']:
                return False
        return True

    def acceptable(self, items, basket):
        return self.valid_offer(items, basket)
