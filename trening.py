import json, os, re, random, urllib.request, urllib.parse

SMIECI_TRENING = ["praw autorskich", "licencji", "creative commons", "isbn", "issn",
                  "zobacz tez", "przypisy", "bibliografia"]
def czy_smiec(tekst):
    t = tekst.lower()
    return any(s in t for s in SMIECI_TRENING)
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
# znajdz mozg.json gdziekolwiek jest
MOZG = None
for korzen, _, pliki in os.walk(BASE):
    if ".git" in korzen: continue
    if "mozg.json" in pliki:
        MOZG = os.path.join(korzen, "mozg.json"); break
if not MOZG: MOZG = os.path.join(BASE, "mozg.json")
print("Mozg:", MOZG)

trzy, dwa = defaultdict(Counter), defaultdict(Counter)
if os.path.exists(MOZG):
    dane = json.load(open(MOZG, encoding="utf-8"))
    for k, v in dane["trzy"].items():
        a, b = k.split(" ", 1); trzy[(a, b)] = Counter(v)
    for k, v in dane["dwa"].items(): dwa[k] = Counter(v)
start = len(trzy)
print("Start:", start, "polaczen")

def czysc(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-ząćęłńóśźż0-9.!? ]", " ", t.lower())).strip()
def ucz(tekst):
    s = czysc(tekst).split()
    for a, b, c in zip(s, s[1:], s[2:]): trzy[(a, b)][c] += 1
    for a, b in zip(s, s[1:]): dwa[a][b] += 1

def pobierz(temat):
    try:
        url = ("https://pl.wikipedia.org/w/api.php?action=query&prop=extracts|links"
               "&explaintext=1&exsectionformat=plain&pllimit=20&format=json&titles="
               + urllib.parse.quote(temat))
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA-trening/3.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
        strona = list(dane["query"]["pages"].values())[0]
        tekst = strona.get("extract", "")[:20000]
        linki = [l["title"] for l in strona.get("links", []) if ":" not in l["title"]]
        return tekst, linki
    except Exception as e:
        print("Blad", temat, e)
        return "", []

TEMaty = ["Polska","Kosmos","Samochód","Plymouth Superbird","Karate","Zwierzęta","Ocean","Muzyka",
"Sport","Historia","Nauka","Góry","Film","Komputer","Dinozaury","Księżyc","Las","Rzeka","Miasto",
"Szkoła","Książka","Gra komputerowa","Fortnite","Minecraft","Roblox","Piłka nożna","Rower","Pociąg",
"Samolot","Statek","Zamek","Król","Wojna światowa","Matematyka","Fizyka","Chemia","Biologia",
"Geografia","Język polski","Anglia","Francja","Niemcy","Japonia","Ameryka","Afryka","Azja","Europa",
"Słońce","Ziemia","Mars","Jowisz","Gwiazda","Wulkan","Pustynia","Wyspa","Jezioro","Zima","Lato"]

tematy = list(TEMaty)
for runda in range(4):
    print(f"Runda {runda+1}: {len(tematy)} tematow, 30 watkow")
    with ThreadPoolExecutor(max_workers=30) as pula:
        wyniki = list(pula.map(pobierz, tematy))
    nowe = []
    for tekst, linki in wyniki:
        if tekst: ucz(tekst)
        nowe.extend(linki)
    random.shuffle(nowe)
    tematy = list(dict.fromkeys(nowe))[:120]
    print("Polaczen teraz:", len(trzy), f"(+{len(trzy)-start})")

print("Zrodlo: YouTube napisy")
try:
    import subprocess, glob
    for temat_yt in ["karate dla dzieci", "Plymouth Superbird", "Fortnite poradnik", "ciekawostki o kosmosie", "Minecraft poradnik"]:
        subprocess.run(["yt-dlp", "--skip-download", "--write-auto-subs", "--sub-lang", "pl",
                        "--sub-format", "vtt", "--max-downloads", "5",
                        "-o", "/tmp/yt-%(id)s", f"ytsearch5:{temat_yt}"],
                       timeout=240, capture_output=True)
    for plik_vtt in glob.glob("/tmp/yt-*.vtt"):
        tekst_vtt = open(plik_vtt, encoding="utf-8", errors="ignore").read()
        czysty_vtt = re.sub(r"<[^>]+>|\d\d:\d\d:\d\d\.\d+ --> .*|WEBVTT", " ", tekst_vtt)
        ucz(czysty_vtt[:30000])
    print("YouTube OK, polaczen:", len(trzy))
except Exception as e: print("YouTube blad", e)
dane = {"trzy": {f"{a} {b}": dict(v) for (a, b), v in trzy.items()},
        "dwa": {k: dict(v) for k, v in dwa.items()}}
json.dump(dane, open(MOZG, "w", encoding="utf-8"), ensure_ascii=False)
print(f"GOTOWE: {start} -> {len(trzy)} polaczen (+{len(trzy)-start})")



# --- NOWY SYSTEM KATEGORII (obok starego, nic nie kasuje) ---
try:
    import nowy_system
    nowy_system.uruchom()
except Exception as e:
    print("[nowy] blad, stary trening dziala dalej:", e)
