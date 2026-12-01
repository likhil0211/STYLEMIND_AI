"""AI provider abstraction. Swap providers via AI_PROVIDER env var."""
import base64, json, os
from abc import ABC, abstractmethod

CATEGORIES = ["jacket", "top", "pants", "shoes", "bag", "dress", "accessory"]

class Provider(ABC):
    name, live = "base", False
    @abstractmethod
    def detect(self, data: bytes, mime: str) -> list: ...

class DemoProvider(Provider):
    """Does NOT analyse the image. Returns a fixed, labelled sample."""
    name = "demo"
    def detect(self, data, mime):
        return [{"category": c, "label": l, "demo": True} for c, l in
                [("jacket", "Jacket"), ("top", "T-shirt"), ("pants", "Jeans"), ("shoes", "Sneakers"), ("bag", "Shoulder bag")]]

class OpenAIProvider(Provider):
    """Real vision call. Needs OPENAI_API_KEY (server-side only). Untested."""
    name, live = "openai", True
    def __init__(self, key, model):
        self.key, self.model = key, model
    def detect(self, data, mime):
        import httpx
        uri = f"data:{mime};base64,{base64.b64encode(data).decode()}"
        prompt = ("List each visible clothing item, shoe, bag or accessory. Reply as JSON: "
                  '{"items":[{"category":"one of %s","label":"short description incl. colour"}]}' % CATEGORIES)
        r = httpx.post("https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.key}"}, timeout=60,
            json={"model": self.model, "response_format": {"type": "json_object"},
                  "messages": [{"role": "user", "content": [{"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": uri}}]}]})
        r.raise_for_status()
        items = json.loads(r.json()["choices"][0]["message"]["content"]).get("items", [])
        return [{"category": i.get("category") if i.get("category") in CATEGORIES else "accessory",
                 "label": str(i.get("label", ""))[:80], "demo": False} for i in items]

def get_provider():
    if os.getenv("AI_PROVIDER", "demo") == "openai" and os.getenv("OPENAI_API_KEY"):
        return OpenAIProvider(os.environ["OPENAI_API_KEY"], os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    return DemoProvider()
