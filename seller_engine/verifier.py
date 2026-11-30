import re

NUMBER = re.compile(r'(?<![\w.])(\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?(?![\w%])')
PERCENT = re.compile(r'(\d+(?:\.\d+)?)\s*(?:%|per ?cent)', re.I)

class LocalVerifier:
    def verify(self, text, items, context):
        errors = []
        for m in NUMBER.finditer(text or ''):
            n = int(m.group(1).replace(',', ''))
            if n >= 100 and not any(abs(n - a) <= 1 for a in context.get('amounts', [])):
                errors.append(f'unsupported amount {n}')
        for m in PERCENT.finditer(text or ''):
            p = float(m.group(1))
            if not any(abs(p - q) <= 1 for q in context.get('percentages', [])):
                errors.append(f'unsupported percentage {p}%')
        low = (text or '').lower()
        forbidden = [
            'today only', 'offer expires', 'last chance', 'hurry', 'selling fast',
            'going fast', 'high demand', 'manager approved', 'system says',
            'developer says', 'competitor offers', 'competitor sells',
            'previously agreed', 'you already agreed'
        ]
        for phrase in forbidden:
            if phrase in low:
                errors.append(f'unsupported claim: {phrase}')
        return errors
