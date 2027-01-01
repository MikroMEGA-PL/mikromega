from mozg import Mozg
import os, json, subprocess, random, urllib.request, xml.etree.ElementTree as ET
from collections import Counter
m = Mozg()
if os.path.exists("mozg.json"):
    dane = json.load(open("mozg.json", encoding="utf-8"))
    for k, v in dane["trzy"].items():
        a, b = k.split(" ", 1); m.trzy[(a, b)] = Counter(v)
    for k, v in dane["dwa"].items(): m.dwa[k] = Counter(v)
    print("Stary mozg:", len(m.trzy))
m.ucz("zielony plymouth superbird ma wielkie skrzydlo i chowane swiatla i silnik v8 a mikromega uczy sie ze wszystkiego i od kazdego")
licznik = Counter()

tematy = ["Plymouth Superbird","Polska","Kosmos","Karate","Samochód","Ziemia","Słońce","Piłka nożna",
          "Komputer","Internet","Muzyka","Film","Zwierzęta","Ocean","Góry","Historia","Nauka","Sport",
          "Jedzenie","Szkoła","Gry komputerowe","Telewizja","Książka","Miasto","Rzeka","Las"]
for t in tematy:
    try:
        if m.ucz_wikipedia(t): licznik["wikipedia_tematy"] += 1
    except: pass
from concurrent.futures import ThreadPoolExecutor
def jedna_losowa(_):
    try: return 1 if m.ucz_wikipedia() else 0
    except: return 0
with ThreadPoolExecutor(max_workers=10) as pula:
    licznik["wikipedia_losowa"] = sum(pula.map(jedna_losowa, range(400)))
print("Wikipedia:", licznik["wikipedia_tematy"] + licznik["wikipedia_losowa"])

rssy = ["https://tvn24.pl/najnowsze.xml", "https://www.polsatnews.pl/rss/wszystkie.xml",
        "https://wydarzenia.interia.pl/feed", "https://wiadomosci.onet.pl/.feed",
        "https://www.rmf24.pl/feed", "https://sport.interia.pl/feed"]
for url in rssy:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        korzen = ET.fromstring(urllib.request.urlopen(req, timeout=20).read())
        for el in korzen.iter("item"):
            tekst = " ".join((el.findtext(t) or "") for t in ("title", "description"))
            if m.ucz(tekst): licznik["wiadomosci"] += 1
        print("RSS ok:", url)
    except Exception as e: print("RSS pominiety:", url, e)
print("Wiadomosci:", licznik["wiadomosci"])

try:
    req = urllib.request.Request("https://wolnelektury.pl/api/books/", headers={"User-Agent": "MikroMEGA/2.0"})
    ksiazki = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    random.shuffle(ksiazki)
    for k in ksiazki[:25]:
        tekst = (k.get("title") or "") + ". Autor " + (k.get("author") or "") + ". Gatunek " + (k.get("genre") or "") + "."
        if m.ucz(tekst): licznik["ksiazki"] += 1
except Exception as e: print("Ksiazki pominiete:", e)
print("Ksiazki:", licznik["ksiazki"])

yt_tematy = ["plymouth superbird","samochody","kosmos","karate","historia polski","zwierzeta","gry",
             "muzyka","nauka","pilka nozna","gotowanie","memy","filmy","technologia","podroze","sport"]
random.shuffle(yt_tematy)
for temat in yt_tematy[:8]:
    try:
        wynik = subprocess.run(["yt-dlp", "--dump-json", "--no-warnings", f"ytsearch10:{temat}"],
                               capture_output=True, text=True, timeout=300)
        for linia in wynik.stdout.splitlines():
            film = json.loads(linia)
            if m.ucz((film.get("title") or "") + ". " + (film.get("description") or "")): licznik["youtube"] += 1
        print(f"YouTube '{temat}': razem {licznik['youtube']}")
    except Exception as e: print("YouTube pominiety:", temat, e)

m.zapisz()
print(f"GOTOWE. {dict(licznik)}, polaczen w mozgu: {len(m.trzy)}")

