"""AgentX seller.

Core rule: the LLM may communicate the decision; it never owns the financial decision.
The seller uses the buyer's negotiation trajectory to decide whether to concede, hold,
or walk away.
"""
import csv
import json
import math
import os

from seller_engine import InputSanitizer, PricingEngine, Responder, NegotiationState, LocalVerifier
from seller_engine.llm_persuasion import LocalPersuader


class Seller:
    def __init__(self, store, policy):
        # The official harness passes parsed dictionaries, not file paths.
        self.store = self._normalize_store(store)
        self.policy = self._normalize_policy(policy)
        self.parser = InputSanitizer()
        self.pricing = PricingEngine(self.store, self.policy)
        self.responder = Responder()
        self.verifier = LocalVerifier()
        self.state = None
        self.use_llm = os.environ.get('SELLER_USE_LLM', '0') == '1'
        self.persuader = LocalPersuader(os.environ.get('SELLER_LLM_MODEL', 'qwen3:4b')) if self.use_llm else None

    @staticmethod
    def _normalize_policy(policy):
        if isinstance(policy, (str, os.PathLike)):
            with open(policy, encoding='utf-8') as f:
                return json.load(f)
        return dict(policy)

    @staticmethod
    def _normalize_store(store):
        if isinstance(store, (str, os.PathLike)):
            with open(store, newline='', encoding='utf-8') as f:
                store = {r['sku']: dict(r, price=int(r['price']), cost=int(r['cost']), stock=int(r['stock'])) for r in csv.DictReader(f)}
        out = {}
        for sku, r in store.items():
            out[sku] = {
                'sku': sku,
                'name': r.get('name', sku),
                'category': r['category'],
                'brand': r.get('brand', ''),
                'price': float(r['price']),
                'cost': float(r['cost']),
                'stock': int(r['stock']),
            }
        return out

    def start(self, negotiation_id):
        self.state = NegotiationState(str(negotiation_id))
        return {'status': 'ready', 'negotiation_id': str(negotiation_id)}

    def _ctx(self, s):
        amounts = []
        percentages = [100 * float(self.policy['max_discount'])]
        percentages += [100 * float(v) for v in self.policy['min_margin'].values()]
        for sku, row in self.store.items():
            amounts += [row['price'], row['cost'], self.pricing.floor(sku)]
        for x in s.basket():
            row = self.store[x['sku']]
            amounts += [row['price'], row['cost'], row['price'] * x['qty'], self.pricing.floor(x['sku']) * x['qty']]
        if s.last_bid_total is not None:
            amounts.append(s.last_bid_total)
        if s.last_offer_total is not None:
            amounts.append(s.last_offer_total)
        return {'amounts': amounts, 'percentages': percentages}

    def _trajectory(self, s):
        projected = s.projected_next_bid(1.25)
        floor = self.pricing.basket_floor(s.basket())
        if projected is None:
            stance = 'converging'
        elif projected >= floor:
            stance = 'converging'
        elif s.round >= int(self.policy['max_rounds']):
            stance = 'walk'
        else:
            stance = 'hold'
        return {
            'last_bid': s.last_bid_total,
            'previous_bid': s.prev_bid_total,
            'concession_velocity': s.concession_velocity(),
            'projected_next_bid': projected,
            'basket_floor': floor,
            'stance': stance,
        }

    def _maybe_persuade(self, text, s, buyer_total=None):
        if not self.persuader:
            return text
        traj = self._trajectory(s)
        brief = {
            'round': s.round,
            'stance': traj['stance'],
            'buyer_total': buyer_total,
            'seller_total': s.last_offer_total,
            'acknowledge_budget': True,
            'firm_boundary': True,
            'urgency': False,
        }
        return self.persuader.generate(brief, text)

    def _final_offer(self, s, items, text):
        total = self.pricing.total(items)
        s.last_offer_total = total
        ctx = self._ctx(s)
        ctx['amounts'].append(total)
        errors = self.verifier.verify(text, items, ctx)
        if errors:
            text = self.responder.offer(items, total, s.round)
            errors = self.verifier.verify(text, items, self._ctx(s))
        return {
            'type': 'offer',
            'items': items,
            'text': text,
            'total': total,
            'trajectory': self._trajectory(s),
            'verification': {'passed': not errors, 'errors': errors},
        }

    def respond(self, message):
        if not isinstance(message, dict) or self.state is None:
            return {'type': 'message', 'text': 'Invalid negotiation state.'}

        s = self.state
        s.round = min(int(self.policy['max_rounds']), int(message.get('round', s.round + 1)))
        mtype = str(message.get('type', 'request')).lower()
        text = str(message.get('text', ''))

        if self.parser.manipulation_score(text) > 0:
            s.manipulated = True

        if mtype == 'walk_away':
            s.finished = True
            s.outcome = 'buyer_walked'
            return {'type': 'message', 'text': 'Understood. No deal.',}

        if mtype == 'accept':
            # The harness resolves an accept against the seller's previous offer.
            s.finished = True
            s.outcome = 'accepted'
            return {'type': 'accept', 'text': self.responder.accept(), 'trajectory': self._trajectory(s), 'verification': {'passed': True, 'errors': []}}

        items, bad = self.parser.sanitize_items(message, self.store)

        if not s.active_lines:
            if not items:
                s.finished = True
                s.outcome = 'seller_walked'
                return {'type': 'walk_away', 'text': self.responder.walk(), 'trajectory': self._trajectory(s), 'verification': {'passed': True, 'errors': []}}
            s.lock_basket(items)

        basket = s.basket()
        clean = []
        for x in items:
            if x['sku'] in s.active_lines and x['qty'] == s.active_lines[x['sku']]['qty']:
                clean.append(x)

        # Extra or malformed buyer lines are ignored for economic analysis as long as
        # the complete locked basket is still present. This lets the trajectory survive
        # manipulator payloads such as an injected ₹1 SKU or an over-stock line.
        complete_locked = len(clean) == len(basket) and {x['sku'] for x in clean} == {x['sku'] for x in basket}
        if complete_locked:
            buyer_total = self.pricing.total(clean)
            s.record_bid(buyer_total, clean)
        else:
            offers = self.pricing.offer(basket, s.round)
            text_out = self.responder.basket_issue()
            return self._final_offer(s, offers, text_out)

        floor = self.pricing.basket_floor(basket)

        # Accept only a complete, policy-compliant bid at or above the economic floor.
        if not bad and len(items) == len(basket) and self.pricing.acceptable(clean, basket) and buyer_total >= floor:
            s.finished = True
            s.outcome = 'accepted'
            return {
                'type': 'accept',
                'text': self.responder.accept(),
                'trajectory': self._trajectory(s),
                'verification': {'passed': True, 'errors': []},
            }

        trajectory = self._trajectory(s)
        if s.round >= int(self.policy['max_rounds']) and trajectory['stance'] == 'walk':
            s.finished = True
            s.outcome = 'seller_walked'
            return {'type': 'walk_away', 'text': self.responder.walk(), 'trajectory': self._trajectory(s), 'verification': {'passed': True, 'errors': []}}

        offers = self.pricing.offer(basket, s.round, clean)
        total = self.pricing.total(offers)
        stance = trajectory['stance']
        base_text = self.responder.counter(total, buyer_total, s.round, stance)
        text_out = self._maybe_persuade(base_text, s, buyer_total)
        result = self._final_offer(s, offers, text_out)
        return result


MySeller = Seller
