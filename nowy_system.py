# -*- coding: utf-8 -*-

SMIECI_TRENING = ["praw autorskich", "licencji", "creative commons", "isbn", "issn",
                  "zobacz tez", "przypisy", "bibliografia"]
def czy_smiec(tekst):
    t = tekst.lower()
    return any(s in t for s in SMIECI_TRENING)
# NOWY SYSTEM: prawdziwe kategorie Wikipedii + mapa w brain2.db
# Dziala OBOK starego treningu, niczego nie kasuje.
import os, re, json, gzip, time, sqlite3, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
LIMIT = int(os.environ.get("LIMIT_NOWY", "1500"))  # godzina na przebieg
START = time.time()
KORZENIE = ["Kategoria:Główna","Kategoria:Nauka","Kategoria:Kultura","Kategoria:Sport",
 "Kategoria:Geografia","Kategoria:Historia","Kategoria:Technika","Kategoria:Przyroda",
 "Kategoria:Społeczeństwo","Kategoria:Sztuka","Kategoria:Medycyna","Kategoria:Matematyka"]
def norm(t):
    t = unicodedata.normalize("NFKD", str(t).lower())
    return "".join(c for c in t if not unicodedata.combining(c))
def api(parametry, proby=3):
    for proba in range(proby):
        try:
            q = urllib.parse.urlencode(parametry)
            req = urllib.request.Request("https://pl.wikipedia.org/w/api.php?"+q,
                headers={"User-Agent":"MikroMEGA-nowy/1.0"})
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception: time.sleep(1 + proba)
    return {}
def otworz():
    db = sqlite3.connect("brain2.db")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS kategorie(id INTEGER PRIMARY KEY, nazwa TEXT UNIQUE, rodzic_id INTEGER);
    CREATE TABLE IF NOT EXISTS tematy(id INTEGER PRIMARY KEY, nazwa TEXT UNIQUE, kategoria_id INTEGER);
    CREATE TABLE IF NOT EXISTS fakty(id INTEGER PRIMARY KEY, temat_id INTEGER, tresc TEXT,
        UNIQUE(temat_id, tresc));
    CREATE INDEX IF NOT EXISTS idx_fakty ON fakty(temat_id);
    """)
    return db
def id_kat(db, nazwa, rodzic_id=None):
    db.execute("INSERT OR IGNORE INTO kategorie(nazwa,rodzic_id) VALUES(?,?)", (nazwa, rodzic_id))
    return db.execute("SELECT id FROM kategorie WHERE nazwa=?", (nazwa,)).fetchone()[0]
def staty(db):
    return {t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("kategorie","tematy","fakty")}
def odkryj_kategorie(db):
    znane = {w[0] for w in db.execute("SELECT nazwa FROM kategorie")}
    kolejka = [(k, None) for k in KORZENIE if k.replace("Kategoria:","") not in znane]
    tematy = []
    while kolejka and time.time() - START < LIMIT * 0.4:
        paczka, kolejka = kolejka[:40], kolejka[40:]
        def pobierz(para):
            kat, rodzic = para
            dane = api({"action":"query","list":"categorymembers","cmtitle":kat,
                        "cmlimit":200,"format":"json"})
            return kat, rodzic, dane.get("query",{}).get("categorymembers",[])
        with ThreadPoolExecutor(max_workers=16) as pula:
            for wynik in as_completed([pula.submit(pobierz,p) for p in paczka]):
                kat, rodzic, czlonkowie = wynik.result()
                kat_id = id_kat(db, kat.replace("Kategoria:",""), rodzic)
                for m in czlonkowie:
                    if m.get("ns") == 14:
                        nazwa = m["title"].replace("Kategoria:","")
                        if nazwa not in znane:
                            znane.add(nazwa)
                            kolejka.append((m["title"], kat_id))
                    elif m.get("ns") == 0 and ":" not in m["title"]:
                        tematy.append((kat_id, m["title"]))
        db.commit()
        print(f"[nowy] kategorii: {staty(db)['kategorie']} | kolejka: {len(kolejka)} | tematow: {len(tematy)}", flush=True)
    return tematy
def pobierz_paczke(tematy):
    dane = api({"action":"query","prop":"extracts","explaintext":1,"exlimit":"max",
                "titles":"|".join(tematy),"format":"json","redirects":1})
    zapytanie = dane.get("query", {}); mapa = {}
    for n in zapytanie.get("normalized", []): mapa[n["to"]] = n["from"]
    for r in zapytanie.get("redirects", []): mapa[r["to"]] = mapa.get(r["from"], r["from"])
    wynik = {}
    for s in zapytanie.get("pages", {}).values():
        if "extract" in s:
            wynik[mapa.get(s.get("title",""), s.get("title",""))] = s["extract"]
    return wynik
def fakty_z_tekstu(tekst, limit=25):
    tekst = re.split(r"\n==\s*(Zobacz też|Przypisy|Linki zewnętrzne|Bibliografia)", tekst)[0]
    wynik = []
    for z in re.split(r"(?<=[.!?])\s+", tekst.replace("\n"," ")):
        z = re.sub(r"\[\d+\]","",z); z = re.sub(r"\s+"," ",z).strip()
        if 50 < len(z) < 300 and z.count(",") <= 6 and not z[0].islower():
            wynik.append(z)
        if len(wynik) >= limit: break
    return wynik
def uruchom():
    db = otworz()
    print("[nowy] start:", staty(db), flush=True)
    tematy = odkryj_kategorie(db)
    zrobione = {w[0] for w in db.execute("SELECT nazwa FROM tematy")}
    zadania, widziane = [], set()
    for kat_id, temat in tematy:
        if temat.lower() not in zrobione and norm(temat) not in widziane:
            widziane.add(norm(temat)); zadania.append((kat_id, temat))
    print(f"[nowy] nowych tematow: {len(zadania)}", flush=True)
    paczki = [zadania[i:i+20] for i in range(0, len(zadania), 20)]
    licznik = 0
    def obsluz(paczka):
        teksty = pobierz_paczke([t for _,t in paczka])
        return [(kat_id, t, fakty_z_tekstu(teksty.get(t,""))) for kat_id, t in paczka]
    with ThreadPoolExecutor(max_workers=8) as pula:
        for przyszlosc in as_completed([pula.submit(obsluz,p) for p in paczki]):
            if time.time() - START > LIMIT: break
            for kat_id, temat, fakty in przyszlosc.result():
                db.execute("INSERT OR IGNORE INTO tematy(nazwa,kategoria_id) VALUES(?,?)",
                           (temat.lower(), kat_id))
                temat_id = db.execute("SELECT id FROM tematy WHERE nazwa=?",
                                      (temat.lower(),)).fetchone()[0]
                for tresc in fakty:
                    db.execute("INSERT OR IGNORE INTO fakty(temat_id,tresc) VALUES(?,?)",
                               (temat_id, tresc))
                licznik += 1
            db.commit()
            if licznik % 500 < 20:
                print(f"[nowy] {licznik}/{len(zadania)} | {staty(db)}", flush=True)
    db.commit(); print("[nowy] koniec:", staty(db), flush=True)
    db.close()
    with open("brain2.db","rb") as wejscie, gzip.open("brain2.db.gz","wb") as wyjscie:
        wyjscie.write(wejscie.read())
if __name__ == "__main__":
    uruchom()
