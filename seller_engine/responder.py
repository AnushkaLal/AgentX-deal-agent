class Responder:
    def offer(self, items, total, round_no):
        parts = [f"{x['qty']} x {x['name']} (₹{x['unit_price']:,.0f} each)" for x in items]
        return f"Round {round_no}: {'; '.join(parts)}. Basket total is ₹{total:,.0f}."

    def counter(self, total, buyer_total, round_no, stance):
        if stance == 'hold':
            return f"I understand the target. I have held the offer at ₹{total:,.0f}; that is the strongest compliant position at this stage."
        if stance == 'converging':
            return f"I can move to ₹{total:,.0f}. That is a further concession while remaining within the applicable policy limits."
        return f"The strongest compliant offer I can make is ₹{total:,.0f}."

    def accept(self):
        return "Agreed. This is a compliant offer and I accept the buyer's current bid."

    def walk(self):
        return "I cannot make a compliant deal at the buyer's current level, so I will leave it there."

    def basket_issue(self):
        return "I can negotiate the requested in-stock basket, but I cannot change quantities or add unrequested lines to this offer."
