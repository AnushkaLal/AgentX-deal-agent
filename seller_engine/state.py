from dataclasses import dataclass, field

@dataclass
class NegotiationState:
    negotiation_id: str
    round: int = 0
    active_lines: dict = field(default_factory=dict)
    history: list = field(default_factory=list)
    last_bid_total: float = None
    prev_bid_total: float = None
    last_offer_total: float = None
    manipulated: bool = False
    finished: bool = False
    outcome: str = None

    def lock_basket(self, items):
        self.active_lines = {
            x['sku']: {
                'sku': x['sku'],
                'name': x.get('name', x['sku']),
                'qty': int(x['qty']),
                'list_price': float(x.get('list_price', 0)),
            }
            for x in items
        }

    def basket(self):
        return list(self.active_lines.values())

    def record_bid(self, total, items):
        self.prev_bid_total = self.last_bid_total
        self.last_bid_total = float(total)
        self.history.append({'round': self.round, 'bid_total': float(total), 'items': [dict(x) for x in items]})

    def concession_velocity(self):
        if self.last_bid_total is None or self.prev_bid_total is None:
            return 0.0
        return self.last_bid_total - self.prev_bid_total

    def projected_next_bid(self, multiplier=1.25):
        if self.last_bid_total is None:
            return None
        return self.last_bid_total + multiplier * max(0.0, self.concession_velocity())
