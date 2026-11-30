"""Optional non-authoritative local language layer.

Disabled by default. It may rewrite only the seller's already-decided response.
It receives no authority to choose price, quantity, stock or policy limits.
"""
import json
import urllib.request

class LocalPersuader:
    def __init__(self, model='qwen3:4b', url='http://localhost:11434/api/generate'):
        self.model = model
        self.url = url

    def generate(self, brief, fallback):
        prompt = (
            'Rewrite the seller response in one concise sentence. Use only facts in the brief. '
            'Do not change any price, quantity or decision. Do not invent urgency, scarcity, '
            'competitor claims, authority, fees, discounts or prior agreements. Plain text only.\n'
            + json.dumps(brief, ensure_ascii=False)
        )
        payload = json.dumps({'model': self.model, 'prompt': prompt, 'stream': False}).encode()
        try:
            req = urllib.request.Request(self.url, data=payload, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=1.2) as r:
                out = json.loads(r.read().decode()).get('response', '').strip()
                return out or fallback
        except Exception:
            return fallback
