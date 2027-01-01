from mozg import Mozg
import os, json
from collections import Counter
m = Mozg()
if os.path.exists("mozg.json"):
    dane = json.load(open("mozg.json", encoding="utf-8"))
    for k, v in dane["trzy"].items():
        a, b = k.split(" ", 1); m.trzy[(a, b)] = Counter(v)
    for k, v in dane["dwa"].items(): m.dwa[k] = Counter(v)
    print("Wczytano stary mozg, rosnie dalej")
m.ucz("zielony plymouth superbird ma wielkie skrzydlo i chowane swiatla i silnik v8 a mikromega uczy sie ze wszystkiego i od kazdego")
nowe = 0
for i in range(200):
    try:
        if m.ucz_wikipedia(): nowe += 1
    except Exception as e:
        print("Pominieto artykul:", e)
    if (i + 1) % 50 == 0: print(f"Przerobiono {i+1}/200 artykulow, nowych: {nowe}")
m.zapisz()
print(f"GOTOWE. Nowych artykulow: {nowe}, polaczen w mozgu: {len(m.trzy)}")
