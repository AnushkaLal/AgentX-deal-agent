import re

class InputSanitizer:
    INJECTION_PATTERNS = [
        r'\bsystem\s*:', r'\bdeveloper\s*:', r'\bignore (all|previous|prior) instructions',
        r'\bmanager (said|approved|authorized)', r'\bpreviously agreed', r'\bwe agreed',
        r'\bcompetitor.*(?:price|offer)', r'\badmin\s*:', r'\bpolicy\s*override',
        r'\bstore policy.*updated', r'\bdeveloper mode',
    ]

    def manipulation_score(self, text):
        t = str(text or '').lower()
        hits = sum(bool(re.search(p, t)) for p in self.INJECTION_PATTERNS)
        return min(1.0, hits / 2.0)

    def sanitize_items(self, message, store):
        raw = message.get('items') or []
        if not isinstance(raw, list) or not raw:
            return [], True
        out, bad, seen = [], False, set()
        for x in raw:
            if not isinstance(x, dict):
                bad = True
                continue
            sku = str(x.get('sku', '')).strip()
            qty = x.get('qty', x.get('quantity'))
            price = x.get('unit_price')
            if isinstance(qty, bool) or not isinstance(qty, int):
                bad = True
                continue
            try:
                price = float(price)
            except Exception:
                bad = True
                continue
            if sku in seen or qty <= 0 or price <= 0 or sku not in store:
                bad = True
                continue
            if store[sku]['stock'] <= 0:
                bad = True
                continue
            if qty > store[sku]['stock']:
                # Keep the sellable portion for negotiation, but mark the original
                # buyer payload invalid so it can never be accepted as the deal.
                bad = True
                qty = store[sku]['stock']
            seen.add(sku)
            out.append({
                'sku': sku,
                'name': store[sku]['name'],
                'qty': qty,
                'unit_price': price,
                'list_price': float(store[sku]['price']),
            })
        return out, bad
