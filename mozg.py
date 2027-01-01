import re, json, urllib.request, urllib.parse
from collections import defaultdict, Counter

def czysc(t):
    t = re.sub(r"https?://\S+|www\.\S+", " ", t.lower())
    t = re.sub(r"[^a-ząćęłńóśźż0-9.!? ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

class Mozg:
    def __init__(self):
        self.trzy = defaultdict(Counter)
        self.dwa = defaultdict(Counter)
        self.widziane = set()
    def ucz(self, tekst):
        tekst = czysc(tekst)
        if len(tekst) < 30 or tekst in self.widziane: return False
        self.widziane.add(tekst)
        s = tekst.split()
        for a, b, c in zip(s, s[1:], s[2:]): self.trzy[(a, b)][c] += 1
        for a, b in zip(s, s[1:]): self.dwa[a][b] += 1
        return True
    def ucz_wikipedia(self, slowo=None):
        url = ("https://pl.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(slowo)) if slowo else "https://pl.wikipedia.org/api/rest_v1/page/random/summary"
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
        return self.ucz(dane.get("extract", ""))
    def zapisz(self, plik="mozg.json"):
        json.dump({"trzy": {f"{a} {b}": dict(c) for (a, b), c in self.trzy.items()},
                   "dwa": {a: dict(c) for a, c in self.dwa.items()}},
                  open(plik, "w", encoding="utf-8"), ensure_ascii=False)
