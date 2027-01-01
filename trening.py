from mozg import Mozg
import os, json, subprocess, random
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
for i in range(150):
    try:
        if m.ucz_wikipedia(): nowe += 1
    except Exception as e: print("Wikipedia pominieta:", e)
print(f"Wikipedia: nowych {nowe}")

tematy = ["plymouth superbird", "samochody sportowe", "kosmos i planety", "karate trening",
          "memy i smieszne filmy", "historia polski", "zwierzeta", "gry komputerowe",
          "muzyka polska", "nauka i wynalazki", "pilka nozna", "gotowanie"]
random.shuffle(tematy)
yt = 0
for temat in tematy[:6]:
    try:
        wynik = subprocess.run(["yt-dlp", "--flat-playlist", "--dump-json", f"ytsearch15:{temat}"],
                               capture_output=True, text=True, timeout=120)
        for linia in wynik.stdout.splitlines():
            film = json.loads(linia)
            tekst = (film.get("title") or "") + ". " + (film.get("description") or "")
            if m.ucz(tekst): yt += 1
        print(f"YouTube '{temat}': nauczono filmow {yt}")
    except Exception as e: print("YouTube pominiety:", temat, e)
m.zapisz()
print(f"GOTOWE. Wikipedia nowych: {nowe}, YouTube filmow: {yt}, polaczen w mozgu: {len(m.trzy)}")
