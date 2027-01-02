import tkinter as tk, os, json, random, re, urllib.request, urllib.parse, sys, datetime, threading, time, hashlib, math, string, subprocess

SMIECI_TRENING = ["praw autorskich", "licencji", "creative commons", "isbn", "issn",
                  "zobacz tez", "przypisy", "bibliografia"]
def czy_smiec(tekst):
    t = tekst.lower()
    return any(s in t for s in SMIECI_TRENING)
from collections import defaultdict, Counter
BASE = os.path.dirname(os.path.abspath(__file__))
LICENCJA = os.path.join(BASE, "licencja.json")
UZYTE = os.path.join(os.environ.get("APPDATA", BASE), "MikroMEGA_uzyte.json")
WERSJA = "MEGA 1"
TLO, BOK, POLE, BABEL, TEKST, SZARY, ZIEL = "#212121", "#171717", "#2f2f2f", "#2f2f2f", "#ececec", "#9b9b9b", "#00e65c"
cache_wiki = {}
model_glosu = {"model": None}
predkosc = {"ms": 14}
glos = {"wlaczony": False}
KLUCZE = set()
try:
    r = urllib.request.Request("https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/klucze.json", headers={"User-Agent": "MikroMEGA/2.0"})
    KLUCZE.update(json.loads(urllib.request.urlopen(r, timeout=10).read().decode("utf-8")))
except: pass

def ikona(o):
    plik = os.path.join(BASE, "ikony", "mikromega.ico")
    try: o.iconbitmap(plik)
    except: pass

def aktywacja():
    if os.path.exists(LICENCJA): return True
    wynik = {"ok": False}
    o = tk.Tk(); o.title("MikroMEGA"); o.geometry("520x580"); o.configure(bg=TLO); ikona(o)
    tk.Label(o, text="M", bg=TLO, fg=ZIEL, font=("Segoe UI", 64, "bold")).pack(pady=(45, 0))
    tk.Label(o, text=f"MikroMEGA {WERSJA}", bg=TLO, fg=TEKST, font=("Segoe UI", 27, "bold")).pack()
    tk.Label(o, text="Wpisz klucz aktywacji", bg=TLO, fg=SZARY, font=("Segoe UI", 12)).pack(pady=14)
    pole = tk.Entry(o, bg=POLE, fg=TEKST, font=("Consolas", 16), justify="center", insertbackground=TEKST, relief="flat")
    pole.pack(fill="x", padx=70, ipady=14); pole.insert(0, "MEGA-"); pole.focus_force()
    blad = tk.Label(o, text="", bg=TLO, fg="#ff6b6b", font=("Segoe UI", 11)); blad.pack(pady=8)
    def sprawdz(e=None):
        k = pole.get().strip().upper()
        uzyte = set(json.load(open(UZYTE, encoding="utf-8"))) if os.path.exists(UZYTE) else set()
        if k in uzyte: blad.config(text="Ten klucz już był użyty")
        elif hashlib.sha256(k.encode()).hexdigest() in KLUCZE:
            uzyte.add(k); json.dump(sorted(uzyte), open(UZYTE, "w", encoding="utf-8"))
            json.dump({"klucz": k}, open(LICENCJA, "w", encoding="utf-8"))
            wynik["ok"] = True; o.destroy()
        else: blad.config(text="Zły klucz")
    tk.Button(o, text="Aktywuj", command=sprawdz, bg="white", fg="black", relief="flat", font=("Segoe UI", 13, "bold"), cursor="hand2").pack(fill="x", padx=70, ipady=11)
    pole.bind("<Return>", sprawdz); o.mainloop()
    return wynik["ok"]

def czysc(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-ząćęłńóśźż0-9.!? ]", " ", t.lower())).strip()
trzy, dwa, temat = defaultdict(Counter), defaultdict(Counter), []
def ucz(tekst, zapisz=True):
    if zapisz and tekst.strip():
        try: open(os.path.join(BASE, "mozg_lokalny.txt"), "a", encoding="utf-8").write(tekst.strip() + "\n")
        except: pass
    s = czysc(tekst).split()
    for a, b, c in zip(s, s[1:], s[2:]): trzy[(a, b)][c] += 2
    for a, b in zip(s, s[1:]): dwa[a][b] += 2
def wczytaj_mozg():
    plik = os.path.join(BASE, "mozg.json")
    if os.path.exists(plik):
        try:
            import orjson; dane = orjson.loads(open(plik, "rb").read())
        except: dane = json.load(open(plik, encoding="utf-8"))
        trzy.clear(); dwa.clear()
        for k, v in dane["trzy"].items():
            a, b = k.split(" ", 1); trzy[(a, b)] = Counter(v)
        for k, v in dane["dwa"].items(): dwa[k] = Counter(v)
def wczytaj_lokalny():
    plik = os.path.join(BASE, "mozg_lokalny.txt")
    if os.path.exists(plik):
        for linia in open(plik, encoding="utf-8"): ucz(linia, zapisz=False)
def doczytaj(slowo):
    if slowo in cache_wiki: return cache_wiki[slowo]
    try:
        url = "https://pl.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(slowo)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        ucz(dane.get("extract", ""))
        wynik = dane.get("extract", "")[:400]
        cache_wiki[slowo] = wynik
        return wynik
    except: return ""
def szukaj_wikipedia(pytanie):
    try:
        url = "https://pl.wikipedia.org/w/api.php?action=opensearch&limit=1&format=json&search=" + urllib.parse.quote(pytanie)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        if len(dane) > 1 and dane[1]: return doczytaj(dane[1][0])
    except: pass
    return ""
PAMIEC = os.path.join(BASE, "pamiec.json")
def pamiec(wartosc=None):
    dane = json.load(open(PAMIEC, encoding="utf-8")) if os.path.exists(PAMIEC) else {}
    if wartosc is not None:
        dane.update(wartosc); json.dump(dane, open(PAMIEC, "w", encoding="utf-8"), ensure_ascii=False)
    return dane
STOLICE = {"francji":"Paryż","niemiec":"Berlin","wloch":"Rzym","hiszpanii":"Madryt","anglii":"Londyn","ukrainy":"Kijów","czech":"Praga","japonii":"Tokio"}
quiz_stan = {"odpowiedz": None}
gra = {"liczba": None}
wisielec = {"slowo": None, "zgadniete": set(), "bledy": 0}
def mow(tekst):
    if not glos["wlaczony"]: return
    def praca():
        try:
            import pyttsx3
            s = pyttsx3.init(); s.setProperty("rate", 170)
            s.say(re.sub(r"[^\w\s.,!?ąćęłńóśźż-]", "", tekst)); s.runAndWait()
        except: pass
    threading.Thread(target=praca, daemon=True).start()
def komendy(pytanie):
    t = czysc(pytanie)
    liczby = [float(x.replace(",", ".")) for x in re.findall(r"\d+[.,]?\d*", t)]
    if quiz_stan["odpowiedz"]:
        dobra = quiz_stan["odpowiedz"]; quiz_stan["odpowiedz"] = None
        return "Brawo, dobra odpowiedź! 🎉" if dobra in t else f"Niestety, dobra odpowiedź to: {dobra}."
    if wisielec["slowo"] and len(t) == 1 and t.isalpha():
        slowo = wisielec["slowo"]
        if t in slowo: wisielec["zgadniete"].add(t)
        else: wisielec["bledy"] += 1
        pokaz = " ".join(l if l in wisielec["zgadniete"] else "_" for l in slowo)
        if "_" not in pokaz: wisielec["slowo"] = None; return f"🎉 Wygrałeś! Słowo to: {slowo}"
        if wisielec["bledy"] >= 6: wisielec["slowo"] = None; return f"💀 Przegrałeś, słowo to: {slowo}"
        return f"{pokaz} (błędy: {wisielec['bledy']}/6) Podaj literę."
    if gra["liczba"] is not None and t.isdigit():
        if int(t) == gra["liczba"]: gra["liczba"] = None; return "🎉 Zgadłeś!"
        return "Za mało!" if int(t) < gra["liczba"] else "Za dużo!"
    if "godzina" in t: return "Jest " + datetime.datetime.now().strftime("%H:%M") + "."
    if "data" in t: return "Dziś jest " + datetime.date.today().strftime("%d.%m.%Y") + "."
    if t.startswith("oblicz"):
        w = re.sub(r"[^0-9+\-*/(). ]", "", pytanie.replace(",", ".").replace("x", "*"))
        try: return f"{w.strip()} = {eval(w)}"
        except: return "Spróbuj: oblicz 25*4+10"
    if "mam na imie" in t:
        imie = t.split("mam na imie")[-1].strip().split()[0].capitalize()
        pamiec({"imie": imie}); return f"Zapamiętałam, {imie}!"
    if "jak mam na imie" in t: return f"Masz na imię {pamiec().get('imie', 'jeszcze nie wiem')}."
    if "zart" in t: return random.choice(["Dlaczego komputer poszedł do lekarza? Bo miał wirusa!", "Dlaczego Superbird nie gra w chowanego? Bo skrzydło go zdradza!"])
    if "ciekawostka o zwierzeciu" in t: return "🐾 " + random.choice(["Ośmiornica ma 3 serca!", "Koala śpi 20 godzin dziennie!", "Rekin jest starszy niż drzewa!"])
    if "ciekawostka" in t or "fakt" in t:
        opis = doczytaj(random.choice(["Kosmos", "Ocean", "Dinozaury", "Księżyc"]))
        return opis.rsplit(".", 1)[0] + "." if opis else "Uczę się na żywo, patrz na licznik!"
    if "quiz stolice" in t:
        kraj = random.choice(list(STOLICE)); quiz_stan["odpowiedz"] = czysc(STOLICE[kraj])
        return f"🏙 Jaka jest stolica {kraj}?"
    if "quiz" in t:
        q, a = random.choice([("Ile to 7 razy 8?", "56"), ("Stolica Polski to?", "warszawa"), ("Ile nóg ma pająk?", "8")])
        quiz_stan["odpowiedz"] = a; return "Quiz! " + q
    if "zagadka" in t:
        quiz_stan["odpowiedz"] = "pianino"; return "🧩 Co ma klucze, ale nie otwiera drzwi?"
    if "wisielec" in t:
        wisielec["slowo"] = random.choice(["superbird", "karate", "komputer", "kosmos"])
        wisielec["zgadniete"] = set(); wisielec["bledy"] = 0
        return "🎮 Wisielec! " + " ".join("_" for _ in wisielec["slowo"]) + " Podaj literę."
    if "zgadnij liczbe" in t:
        gra["liczba"] = random.randint(1, 20); return "🎲 Pomyślałam liczbę 1-20. Zgaduj!"
    if t in ("kamien", "papier", "nozyce"):
        moje = random.choice(["kamien", "papier", "nozyce"])
        wygrywa = {"kamien": "nozyce", "papier": "kamien", "nozyce": "papier"}
        return f"Ja: {moje}. " + ("Remis!" if moje == t else "Wygrałeś! 🎉" if wygrywa[t] == moje else "Wygrałam! 😎")
    if "kostka 20" in t: return f"🎲 K20: {random.randint(1, 20)}"
    if "kostk" in t: return f"🎲 Wypadło: {random.randint(1, 6)}"
    if "rzut moneta" in t: return "🪙 " + random.choice(["Orzeł!", "Reszka!"])
    if "pogoda" in t:
        try:
            req = urllib.request.Request("https://wttr.in/Chelm?format=%C+%t+wiatr+%w", headers={"User-Agent": "MikroMEGA/2.0"})
            return "🌦 Pogoda w Chełmie: " + urllib.request.urlopen(req, timeout=8).read().decode("utf-8").strip()
        except: return "Nie mogę sprawdzić pogody."
    if "kurs" in t:
        waluta = "EUR" if "euro" in t else "USD"
        try:
            req = urllib.request.Request(f"https://api.nbp.pl/api/exchangerates/rates/a/{waluta}/?format=json", headers={"User-Agent": "MikroMEGA/2.0"})
            dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
            return f"💱 1 {waluta} = {dane['rates'][0]['mid']} zł"
        except: return "Nie mogę sprawdzić kursu."
    if t.startswith("notatka"):
        tresc = pytanie.split(":", 1)[-1].strip()
        n = pamiec().get("notatki", []); n.append(tresc); pamiec({"notatki": n})
        return f"📝 Zapisane: {tresc}"
    if "notatki" in t:
        n = pamiec().get("notatki", [])
        return "📝 " + "; ".join(n) if n else "Brak notatek. Napisz: notatka: kupić mleko"
    if "do zakupow" in t:
        rzecz = t.split("do zakupow")[-1].strip()
        z = pamiec().get("zakupy", []); z.append(rzecz); pamiec({"zakupy": z})
        return f"🛒 Dodane: {rzecz}"
    if "zakupy" in t:
        z = pamiec().get("zakupy", [])
        return "🛒 " + ", ".join(z) if z else "Lista zakupów pusta."
    if t.startswith("todo dodaj"):
        rzecz = pytanie[10:].strip(); todo = pamiec().get("todo", []); todo.append(rzecz); pamiec({"todo": todo})
        return f"✅ Todo: {rzecz}"
    if "todo" in t:
        todo = pamiec().get("todo", [])
        return "✅ " + "; ".join(todo) if todo else "Todo puste."
    if t.startswith("przypomnij za"):
        try:
            sekund = int(re.search(r"\d+", t).group())
            def alarm():
                time.sleep(sekund)
                subprocess.Popen(["powershell", "-Command", "Add-Type -AssemblyName PresentationFramework; [System.Windows.MessageBox]::Show('Przypomnienie od MikroMEGA!','MikroMEGA')"])
            threading.Thread(target=alarm, daemon=True).start()
            return f"⏰ Przypomnę za {sekund} sekund."
        except: return "Napisz: przypomnij za 10 sekund"
    if t.startswith("kolor"):
        for nazwa, kod in {"niebieski":"#10233f","zielony":"#0f2e1a","fioletowy":"#2a1440","czarny":"#000000","szary":"#212121"}.items():
            if nazwa in t: return f"KOLOR:{kod}:Zmieniłam kolor na {nazwa}! 🎨"
        return "Kolory: niebieski, zielony, fioletowy, czarny, szary"
    if "pisz szybko" in t: predkosc["ms"] = 5; return "⚡ Piszę szybko!"
    if "pisz wolno" in t: predkosc["ms"] = 120; return "🐌 Piszę wolno..."
    if "haslo" in t:
        znaki = string.ascii_letters + string.digits + "!@#$%"
        return "🔑 " + "".join(random.choice(znaki) for _ in range(14))
    if "nick" in t: return "🎮 " + random.choice(["Zielony", "Turbo", "Mega"]) + random.choice(["Superbird", "Smok", "Wilk"]) + str(random.randint(10, 99))
    if "temat" in t: return "💬 " + random.choice(["Gdybyś miał supermoc, co by to było?", "Jaki samochód jest najlepszy i dlaczego Superbird?", "Gdzie byś poleciał rakietą?"])
    if "statystyk" in t: return f"📊 Połączeń: {len(trzy)}, słów: {len(dwa)}"
    if "ile polaczen" in t or "ile umiesz" in t: return f"🧠 Mam {len(trzy)} połączeń i rosnę!"
    if "narysuj" in t: return "🎨 Zielony Superbird:\n   ____/  |   \\____\n  /__/________\\__\\\n |__/ (o)  (o) \\__|==="
    if "silnia" in t and liczby: return f"{int(liczby[0])}! = {math.factorial(int(liczby[0]))}"
    if "pierwiastek" in t and liczby: return f"√{liczby[0]:g} = {round(math.sqrt(liczby[0]), 3)}"
    if "srednia" in t and liczby: return f"📊 Średnia: {round(sum(liczby)/len(liczby), 2)}"
    if "sortuj" in t and liczby: return "📊 " + ", ".join(f"{x:g}" for x in sorted(liczby))
    if "ile dni do swiat" in t:
        dzis = datetime.date.today(); swieta = datetime.date(dzis.year, 12, 24)
        if swieta < dzis: swieta = datetime.date(dzis.year + 1, 12, 24)
        return f"🎄 Do świąt {(swieta - dzis).days} dni!"
    if "planety" in t: return "🪐 Merkury, Wenus, Ziemia, Mars, Jowisz, Saturn, Uran, Neptun"
    if "stolica" in t:
        for kraj, s in STOLICE.items():
            if kraj in t: return f"🏙 {s}"
    if "kim jestes" in t: return f"Jestem MikroMEGA {WERSJA}, uczę się ze wszystkiego i od Ciebie!"
    if "dziekuje" in t: return "Nie ma za co! 😊"
    if t in ("czesc", "hej", "witaj", "siema", "dzien dobry"):
        imie = pamiec().get("imie", "")
        return f"Cześć{(' ' + imie) if imie else ''}! Co robimy?"
    return None
def sprawdz_zrodla(pytanie_info):
    wyniki = []
    opis_pl = szukaj_wikipedia(pytanie_info)
    if opis_pl: wyniki.append(("📚 Wikipedia PL", opis_pl.split(".")[0] + "."))
    try:
        url = "https://en.wikipedia.org/w/api.php?action=opensearch&limit=1&format=json&search=" + urllib.parse.quote(pytanie_info)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        if len(dane) > 2 and dane[2]: wyniki.append(("🌍 Wikipedia EN", dane[2][0][:220]))
    except: pass
    try:
        url = "https://api.duckduckgo.com/?format=json&no_html=1&q=" + urllib.parse.quote(pytanie_info)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        if dane.get("AbstractText"): wyniki.append(("🦆 DuckDuckGo", dane["AbstractText"][:220]))
    except: pass
    if not wyniki: return "🔍 Żadne źródło nic nie znalazło, spróbuj inaczej."
    for _, tekst_z in wyniki: ucz(tekst_z)
    linie = [f"🔍 Sprawdziłam w {len(wyniki)} źródłach:"]
    for nazwa, tekst_z in wyniki: linie.append(f"{nazwa}: {tekst_z}")
    linie.append("✅ Źródła się zgadzają" if len(wyniki) >= 2 else "⚠️ Tylko 1 źródło, uważaj")
    return "\n".join(linie)
def komendy15(pytanie):
    t = czysc(pytanie)
    if t.startswith("sprawdz") or t.startswith("sprawdź"):
        info = pytanie.split(":", 1)[-1].strip() if ":" in pytanie else pytanie[7:].strip()
        return sprawdz_zrodla(info)
    if t.startswith("filmiki") or t.startswith("youtube"):
        temat_f = pytanie.split(":", 1)[-1].strip() if ":" in pytanie else "karate"
        import webbrowser
        webbrowser.open("https://www.youtube.com/results?search_query=" + urllib.parse.quote(temat_f))
        return f"🎬 Otwieram filmiki na YouTube: {temat_f}"
    return None
def odpowiedz(pytanie):
    specjalna = komendy(pytanie)
    if specjalna: return specjalna
    slowa = czysc(pytanie).split()
    puste = {"co","to","jest","czym","jak","dlaczego","opowiedz","o","mi","prosze","powiedz","kto","gdzie","kiedy"}
    wazne = [s for s in slowa if s not in puste and len(s) > 2]
    if pytanie.strip().endswith("?") or slowa[:1] in (["opowiedz"], ["powiedz"]):
        opis = szukaj_wikipedia(" ".join(wazne))
        if opis:
            ucz(pytanie)
            return ". ".join([z.strip() for z in opis.split(".") if z.strip()][:2]) + "."
    start = None
    for a, b in zip(wazne, wazne[1:]):
        if (a, b) in trzy: start = (a, b)
    if not start:
        znane = [s for s in wazne if s in dwa]
        if znane: start = (znane[-1], random.choice(list(dwa[znane[-1]])))
    if not start:
        ucz(pytanie)
        return "Nie znam tego jeszcze, ale właśnie się uczę. Zapytaj o coś innego."
    zdanie, uzyte = list(start), set()
    for _ in range(26):
        opcje = trzy.get((zdanie[-2], zdanie[-1])) or dwa.get(zdanie[-1])
        if not opcje: break
        kandydaci = [k for k in opcje if (zdanie[-1], k) not in uzyte] or list(opcje)
        nastepne = random.choices(kandydaci, weights=[opcje[k] for k in kandydaci])[0]
        uzyte.add((zdanie[-1], nastepne)); zdanie.append(nastepne)
        if nastepne.endswith((".", "!")) and len(zdanie) > 8: break
    ucz(pytanie)
    wynik = " ".join(zdanie).strip(" ?").capitalize()
    return wynik if wynik.endswith((".", "!")) else wynik + "."

# --- MONITOR TRENINGU W CHMURZE ---
def monitor_treningu(okno):
    import threading, urllib.request, json as _json, datetime
    etykieta = tk.Label(okno, text="☁️ Trening: sprawdzam...", bg="#16213e",
                        fg="#aaaaaa", font=("Segoe UI", 11, "bold"))
    etykieta.pack(fill="x", padx=12, pady=(4, 4))
    def sprawdz():
        try:
            req = urllib.request.Request(
                "https://api.github.com/repos/MikroMEGA-PL/mikromega/actions/runs?per_page=1",
                headers={"User-Agent": "MikroMEGA-app", "Accept": "application/vnd.github+json"})
            dane = _json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
            bieg = dane["workflow_runs"][0]
            start = datetime.datetime.fromisoformat(bieg["created_at"].replace("Z", "+00:00"))
            minuty = int((datetime.datetime.now(datetime.timezone.utc) - start).total_seconds() // 60)
            if bieg["status"] == "in_progress":
                tekst, kolor = f"☁️ Trening LECI od {minuty} min: {bieg['name']}", "#2ecc71"
            elif bieg["status"] == "queued":
                tekst, kolor = "☁️ Trening czeka w kolejce...", "#f1c40f"
            elif bieg["conclusion"] == "success":
                tekst, kolor = f"☁️ Ostatni trening OK ({minuty} min temu): {bieg['name']}", "#2ecc71"
            else:
                tekst, kolor = f"☁️ Ostatni trening: {bieg['conclusion']} ({minuty} min temu)", "#e94560"
        except Exception:
            tekst, kolor = "☁️ Trening: brak polaczenia z GitHubem", "#aaaaaa"
        okno.after(0, lambda: etykieta.config(text=tekst, fg=kolor))
        okno.after(30000, lambda: threading.Thread(target=sprawdz, daemon=True).start())
    threading.Thread(target=sprawdz, daemon=True).start()

def zywe_uczenie(okno, status):
    tematy = ["Kosmos","Polska","Samochód","Zwierzęta","Ocean","Muzyka","Sport","Historia","Nauka","Góry","Film","Komputer","Karate","Dinozaury","Księżyc","Las"]
    start = len(trzy)
    def praca():
        while True:
            temat_u = random.choice(tematy)
            doczytaj(temat_u)
            tekst = f"🧠 {len(trzy)} (+{len(trzy)-start}) • uczy się: {temat_u}"
            try: okno.after(0, lambda t=tekst: status.config(text=t))
            except: return
            time.sleep(10)
    threading.Thread(target=praca, daemon=True).start()
def sprawdz_mozg_i_aplikacje(okno, status):
    def praca():
        while True:
            try:
                req = urllib.request.Request("https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/mozg.json", headers={"User-Agent": "MikroMEGA/2.0"})
                dane = urllib.request.urlopen(req, timeout=20).read()
                plik = os.path.join(BASE, "mozg.json")
                stara = hashlib.md5(open(plik, "rb").read()).hexdigest() if os.path.exists(plik) else ""
                if hashlib.md5(dane).hexdigest() != stara:
                    open(plik, "wb").write(dane); wczytaj_mozg(); wczytaj_lokalny()
                req = urllib.request.Request("https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/app/mikromega.py?t=" + str(int(time.time())), headers={"User-Agent": "MikroMEGA/2.0"})
                nowa = urllib.request.urlopen(req, timeout=20).read()
                plik_app = os.path.abspath(__file__)
                if hashlib.md5(nowa).hexdigest() != hashlib.md5(open(plik_app, "rb").read()).hexdigest():
                    open(plik_app, "wb").write(nowa)
                    okno.after(0, lambda: status.config(text="🔄 nowa wersja! Restartuję..."))
                    time.sleep(3)
                    subprocess.Popen([sys.executable, plik_app])
                    okno.after(0, okno.destroy)
                    return
            except: pass
            time.sleep(60 * 60)
    threading.Thread(target=praca, daemon=True).start()
def status_chmury(okno, etykieta, pasek):
    start = time.time()
    def praca():
        while True:
            trening, mozg_kiedy = "?", "?"
            try:
                req = urllib.request.Request("https://api.github.com/repos/MikroMEGA-PL/mikromega/actions/runs?per_page=1", headers={"User-Agent": "MikroMEGA/2.0"})
                bieg = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))["workflow_runs"][0]
                trening = "trenuje teraz 💪" if bieg["status"] == "in_progress" else (bieg["conclusion"] or bieg["status"])
            except: pass
            try:
                req = urllib.request.Request("https://api.github.com/repos/MikroMEGA-PL/mikromega/commits?path=mozg.json&per_page=1", headers={"User-Agent": "MikroMEGA/2.0"})
                mozg_kiedy = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))[0]["commit"]["author"]["date"][11:16] + " UTC"
            except: pass
            zostalo = 60 - int((time.time() - start) // 60) % 60
            tekst = f"  ☁️ update za {zostalo} min (co 15 min)\n  🧠 trening: {trening}\n  📚 nowy mózg: {mozg_kiedy}\n  🔢 połączeń: {len(trzy)}"
            szer = max(4, int(220 * ((time.time() - start) % 3600) / 3600))
            try: okno.after(0, lambda t=tekst, s=szer: (etykieta.config(text=t), pasek.config(width=s)))
            except: return
            time.sleep(30)
    threading.Thread(target=praca, daemon=True).start()
def preload_glosu():
    def praca():
        try:
            from vosk import Model, SetLogLevel
            SetLogLevel(-1)
            model_glosu["model"] = Model(os.path.join(BASE, "model-pl"))
        except: pass
    threading.Thread(target=praca, daemon=True).start()

if aktywacja():
    wczytaj_mozg(); wczytaj_lokalny()
    CZATY_PLIK = os.path.join(BASE, "czaty.json")
    def wczytaj_czaty():
        try: return json.load(open(CZATY_PLIK, encoding="utf-8"))
        except: return []
    def zapisz_czaty(): json.dump(czaty, open(CZATY_PLIK, "w", encoding="utf-8"), ensure_ascii=False)
    czaty = wczytaj_czaty(); aktywny = {"id": None}
    o = tk.Tk(); o.title(f"MikroMEGA {WERSJA}"); o.geometry("1200x800"); o.minsize(900, 600); o.configure(bg=TLO); ikona(o); o.state("zoomed"); monitor_treningu(o)
    bok = tk.Frame(o, bg=BOK, width=270); bok.pack(side="left", fill="y"); bok.pack_propagate(False)
    logo = tk.Frame(bok, bg=BOK); logo.pack(fill="x", padx=16, pady=(20, 6))
    tk.Label(logo, text=" M ", bg=ZIEL, fg="black", font=("Segoe UI", 16, "bold")).pack(side="left")
    tk.Label(logo, text=" MikroMEGA", bg=BOK, fg=TEKST, font=("Segoe UI", 16, "bold")).pack(side="left")
    tk.Label(bok, text=f"    {WERSJA} • uczy się na żywo", bg=BOK, fg=SZARY, font=("Segoe UI", 10)).pack(anchor="w", padx=16)
    glowna = tk.Frame(o, bg=TLO); glowna.pack(side="left", fill="both", expand=True)
    gora = tk.Frame(glowna, bg=TLO); gora.pack(fill="x")
    tytul_gora = tk.Label(gora, text=f"MikroMEGA {WERSJA}  ⌄", bg=TLO, fg=TEKST, font=("Segoe UI", 15, "bold"))
    tytul_gora.pack(side="left", padx=22, pady=16)
    status = tk.Label(gora, text=f"🧠 {len(trzy)} połączeń", bg=TLO, fg=ZIEL, font=("Segoe UI", 11))
    status.pack(side="right", padx=22)
    motyw = {"i": 0}
    def zmien_motyw():
        kolory = ["#212121", "#0f2e1a", "#10233f", "#2a1440"]
        motyw["i"] = (motyw["i"] + 1) % len(kolory); k = kolory[motyw["i"]]
        glowna.config(bg=k); obszar.config(bg=k); wnetrze.config(bg=k); gora.config(bg=k)
    def statystyki():
        import tkinter.messagebox as mb
        mb.showinfo("MikroMEGA", f"Połączeń: {len(trzy)}\nCzatów: {len(czaty)}\nUpdate: co 1 godzinę\nTrening: w chmurze")
    tk.Button(gora, text="📊", command=statystyki, bg=TLO, fg=TEKST, relief="flat", font=("Segoe UI", 14), cursor="hand2", activebackground=POLE).pack(side="right", padx=4)
    tk.Button(gora, text="🌙", command=zmien_motyw, bg=TLO, fg=TEKST, relief="flat", font=("Segoe UI", 14), cursor="hand2", activebackground=POLE).pack(side="right", padx=4)
    tk.Label(gora, text="☁️ co 15 min", bg=POLE, fg=ZIEL, font=("Segoe UI", 10, "bold"), padx=8, pady=3).pack(side="right", padx=6)
    obszar = tk.Canvas(glowna, bg=TLO, highlightthickness=0)
    pasek_scroll = tk.Scrollbar(glowna, orient="vertical", command=obszar.yview)
    obszar.configure(yscrollcommand=pasek_scroll.set)
    pasek_scroll.pack(side="right", fill="y"); obszar.pack(fill="both", expand=True)
    wnetrze = tk.Frame(obszar, bg=TLO)
    okno_id = obszar.create_window((0, 0), window=wnetrze, anchor="nw")
    wnetrze.bind("<Configure>", lambda e: obszar.configure(scrollregion=obszar.bbox("all")))
    obszar.bind("<Configure>", lambda e: obszar.itemconfig(okno_id, width=e.width))
    obszar.bind_all("<MouseWheel>", lambda e: obszar.yview_scroll(int(-e.delta / 60), "units"))
    czcionka = {"rozmiar": 13}; ostatnie = {"pytanie": "", "odpowiedz": ""}
    def przewin(): o.after(60, lambda: obszar.yview_moveto(1.0))
    def godzina(): return datetime.datetime.now().strftime("%H:%M")
    def ekran_startowy():
        for d in list(wnetrze.winfo_children()): d.destroy()
        start = tk.Frame(wnetrze, bg=TLO); start.pack(pady=(100, 10))
        tk.Label(start, text=" M ", bg=ZIEL, fg="black", font=("Segoe UI", 30, "bold")).pack()
        tk.Label(start, text="W czym mogę pomóc?", bg=TLO, fg=TEKST, font=("Segoe UI", 28, "bold")).pack(pady=14)
        karty = tk.Frame(start, bg=TLO); karty.pack(pady=10)
        for i, (ik, tekst) in enumerate([("🚗","Zielony plymouth superbird"),("🥋","Co to jest karate?"),("🌦","Pogoda"),("🧩","Zagadka"),("🎮","Wisielec"),("💬","Temat do rozmowy")]):
            tk.Button(karty, text=f"{ik}\n{tekst}", command=lambda t=tekst: wyslij_tekst(t), bg=POLE, fg=TEKST, relief="flat", font=("Segoe UI", 11), width=24, height=3, cursor="hand2", activebackground="#3a3a3a", activeforeground=TEKST, wraplength=190).grid(row=i//3, column=i%3, padx=7, pady=7)
        return start
    start_ekran = [ekran_startowy()]
    def dymek(kto, tekst, natychmiast=False, czas=None):
        if start_ekran[0] is not None and start_ekran[0].winfo_exists():
            start_ekran[0].destroy(); start_ekran[0] = None
        rzad = tk.Frame(wnetrze, bg=TLO); rzad.pack(fill="x", padx=90, pady=7)
        if kto == "Ty":
            tk.Label(rzad, text=" Ty ", bg="#444444", fg=TEKST, font=("Segoe UI", 11, "bold")).pack(side="right", anchor="n")
            kolumna = tk.Frame(rzad, bg=TLO); kolumna.pack(side="right", padx=10)
            tk.Label(kolumna, text=tekst, bg=BABEL, fg=TEKST, font=("Segoe UI", czcionka["rozmiar"]), wraplength=620, justify="left", padx=16, pady=11).pack(anchor="e")
            tk.Label(kolumna, text=czas or godzina(), bg=TLO, fg=SZARY, font=("Segoe UI", 8)).pack(anchor="e")
            przewin(); return
        tk.Label(rzad, text=" M ", bg=ZIEL, fg="black", font=("Segoe UI", 11, "bold")).pack(side="left", anchor="n")
        kolumna = tk.Frame(rzad, bg=TLO); kolumna.pack(side="left", padx=10, fill="x", expand=True)
        balon = tk.Label(kolumna, text=tekst if natychmiast else "", bg=TLO, fg=TEKST, font=("Segoe UI", czcionka["rozmiar"]), wraplength=760, justify="left", anchor="w")
        balon.pack(anchor="w")
        dol_rzad = tk.Frame(kolumna, bg=TLO); dol_rzad.pack(anchor="w", pady=3)
        for napis, akcja in [("⧉", lambda: (o.clipboard_clear(), o.clipboard_append(tekst))),
                             ("↻", lambda: wyslij_tekst(ostatnie["pytanie"], pokaz=False) if ostatnie["pytanie"] else None),
                             ("👍", lambda: (ucz(tekst), status.config(text="👍 nauczyłam się!"))),
                             ("👎", lambda: status.config(text="👎 ok, postaram się lepiej"))]:
            tk.Button(dol_rzad, text=napis, command=akcja, bg=TLO, fg=SZARY, relief="flat", font=("Segoe UI", 12), cursor="hand2", activebackground=POLE, activeforeground=TEKST).pack(side="left", padx=2)
        tk.Label(dol_rzad, text=czas or godzina(), bg=TLO, fg=SZARY, font=("Segoe UI", 8)).pack(side="left", padx=8)
        if not natychmiast:
            slowa = tekst.split(" ")
            def krok(i=0):
                if i <= len(slowa):
                    balon.config(text=" ".join(slowa[:i]) + (" ▌" if i < len(slowa) else ""))
                    przewin(); o.after(predkosc["ms"], krok, i + 1)
            krok(); mow(tekst)
        przewin()
    def biezacy_czat():
        for c in czaty:
            if c["id"] == aktywny["id"]: return c
    def zapisz_wiadomosc(kto, tekst):
        czat = biezacy_czat()
        if czat is None:
            czat = {"id": int(time.time() * 1000), "tytul": tekst[:34], "wiadomosci": []}
            czaty.insert(0, czat); aktywny["id"] = czat["id"]
        czat["wiadomosci"].append([kto, tekst, godzina()])
        dane = pamiec(); historia = dane.get("historia_wszystkiego", [])
        historia.append([kto, tekst, str(datetime.datetime.now())])
        pamiec({"historia_wszystkiego": historia[-500:]})
        ucz(tekst); zapisz_czaty(); odswiez_sidebar()
    def wyslij_tekst(t, pokaz=True):
        if not t: return
        ostatnie["pytanie"] = t
        if pokaz: dymek("Ty", t); zapisz_wiadomosc("Ty", t)
        status.config(text="✍️ pisze...")
        def praca():
            try: odp = odpowiedz(t)
            except Exception as e: odp = f"BLAD ODPOWIEDZI: {e}"
            ostatnie["odpowiedz"] = odp
            if odp.startswith("KOLOR:"):
                _, kod_koloru, odp = odp.split(":", 2)
                o.after(0, lambda: (obszar.config(bg=kod_koloru), wnetrze.config(bg=kod_koloru), glowna.config(bg=kod_koloru)))
            o.after(0, lambda: (dymek("Mega", odp), zapisz_wiadomosc("Mega", odp)))
        threading.Thread(target=praca, daemon=True).start()
    def otworz_czat(czat):
        aktywny["id"] = czat["id"]; tytul_gora.config(text=czat["tytul"] + "  ⌄")
        for d in list(wnetrze.winfo_children()): d.destroy()
        start_ekran[0] = None
        for kto, tekst, *reszta in czat["wiadomosci"]:
            dymek(kto, tekst, natychmiast=True, czas=reszta[0] if reszta else "")
            if kto == "Ty": ostatnie["pytanie"] = tekst
        odswiez_sidebar(); przewin()
    def usun_czat(czat):
        czaty.remove(czat); zapisz_czaty()
        if aktywny["id"] == czat["id"]:
            aktywny["id"] = None; tytul_gora.config(text=f"MikroMEGA {WERSJA}  ⌄"); start_ekran[0] = ekran_startowy()
        odswiez_sidebar()
    def nowy_czat():
        aktywny["id"] = None; tytul_gora.config(text=f"MikroMEGA {WERSJA}  ⌄")
        start_ekran[0] = ekran_startowy(); odswiez_sidebar(); pole.focus_set()
    tk.Button(bok, text="✎   Nowy czat", command=nowy_czat, bg=BOK, fg=TEKST, relief="flat", font=("Segoe UI", 13), anchor="w", cursor="hand2", activebackground="#2a2a2a", activeforeground=TEKST).pack(fill="x", padx=12, pady=(22, 8), ipady=9)
    szukaj = tk.Entry(bok, bg=POLE, fg=TEKST, font=("Segoe UI", 11), insertbackground=TEKST, relief="flat")
    szukaj.pack(fill="x", padx=12, ipady=7); szukaj.insert(0, "Szukaj czatów...")
    szukaj.bind("<FocusIn>", lambda e: szukaj.delete(0, "end") if szukaj.get() == "Szukaj czatów..." else None)
    szukaj.bind("<KeyRelease>", lambda e: odswiez_sidebar())
    tk.Label(bok, text="  Rozmowy", bg=BOK, fg=SZARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=8)
    lista_czatow = tk.Frame(bok, bg=BOK); lista_czatow.pack(fill="both", expand=True)
    chmura_info = tk.Label(bok, text="  ☁️ sprawdzam chmurę...", bg=BOK, fg=ZIEL, font=("Segoe UI", 10), justify="left")
    chmura_info.pack(side="bottom", anchor="w", padx=12, pady=6)
    pasek_tlo = tk.Frame(bok, bg="#333333", height=8, width=220); pasek_tlo.pack(side="bottom", anchor="w", padx=16, pady=4); pasek_tlo.pack_propagate(False)
    pasek_update = tk.Frame(pasek_tlo, bg=ZIEL, height=8, width=10); pasek_update.pack(side="left")
    tk.Label(bok, text="  🎤 głos PL • 🔊 czyta • 🧠 rośnie", bg=BOK, fg=SZARY, font=("Segoe UI", 10)).pack(side="bottom", anchor="w", padx=12, pady=8)
    def odswiez_sidebar():
        for d in list(lista_czatow.winfo_children()): d.destroy()
        fraza = szukaj.get().strip().lower()
        if fraza == "szukaj czatów...": fraza = ""
        widoczne = [c for c in czaty if fraza in c["tytul"].lower()]
        if not widoczne:
            tk.Label(lista_czatow, text="  Brak zapisanych czatów", bg=BOK, fg=SZARY, font=("Segoe UI", 11)).pack(anchor="w", padx=12, pady=6)
            return
        for czat in widoczne:
            rzad = tk.Frame(lista_czatow, bg="#2a2a2a" if czat["id"] == aktywny["id"] else BOK)
            rzad.pack(fill="x", padx=8, pady=2)
            tk.Button(rzad, text="  " + czat["tytul"], command=lambda c=czat: otworz_czat(c), bg=rzad["bg"], fg=TEKST, relief="flat", font=("Segoe UI", 11), anchor="w", cursor="hand2", activebackground="#2a2a2a", activeforeground=TEKST).pack(side="left", fill="x", expand=True, ipady=6)
            tk.Button(rzad, text="🗑", command=lambda c=czat: usun_czat(c), bg=rzad["bg"], fg=SZARY, relief="flat", font=("Segoe UI", 10), cursor="hand2", activebackground="#2a2a2a", activeforeground="#ff6b6b").pack(side="right", padx=4)
    dol = tk.Frame(glowna, bg=TLO); dol.pack(fill="x", padx=90, pady=(6, 4))
    ramka = tk.Frame(dol, bg=POLE, highlightbackground="#444444", highlightthickness=1); ramka.pack(fill="x")
    tk.Label(ramka, text="  +", bg=POLE, fg=SZARY, font=("Segoe UI", 19)).pack(side="left", padx=8)
    pole = tk.Entry(ramka, bg=POLE, fg=SZARY, font=("Segoe UI", 14), insertbackground=TEKST, relief="flat")
    pole.pack(side="left", fill="x", expand=True, ipady=16); pole.insert(0, "Zapytaj MikroMEGA...")
    pole.bind("<FocusIn>", lambda e: (pole.delete(0, "end"), pole.config(fg=TEKST)) if pole.get() == "Zapytaj MikroMEGA..." else None)
    def wyslij(e=None):
        t = pole.get().strip()
        if t == "Zapytaj MikroMEGA...": t = ""
        pole.delete(0, "end"); wyslij_tekst(t)
    nagrywanie = {"wlaczone": False}
    def mikrofon():
        if nagrywanie["wlaczone"]:
            nagrywanie["wlaczone"] = False; return
        nagrywanie["wlaczone"] = True
        status.config(text="🎤 słucham... kliknij mikrofon jeszcze raz")
        def praca():
            try:
                import sounddevice as sd, queue
                from vosk import Model, KaldiRecognizer, SetLogLevel
                SetLogLevel(-1)
                rozpoznawacz = KaldiRecognizer(model_glosu["model"] or Model(os.path.join(BASE, "model-pl")), 16000)
                kolejka = queue.Queue(); czesci = []
                with sd.RawInputStream(samplerate=16000, blocksize=4000, dtype="int16", channels=1, callback=lambda d, r, c, s: kolejka.put(bytes(d))):
                    while nagrywanie["wlaczone"]:
                        try: dane = kolejka.get(timeout=0.3)
                        except: continue
                        if rozpoznawacz.AcceptWaveform(dane):
                            wynik = json.loads(rozpoznawacz.Result()).get("text", "")
                            if wynik: czesci.append(wynik)
                        else:
                            czesciowy = json.loads(rozpoznawacz.PartialResult()).get("partial", "")
                            if czesciowy: o.after(0, lambda t=czesciowy: status.config(text=f"🎤 słyszę: {t}"))
                koncowy = json.loads(rozpoznawacz.FinalResult()).get("text", "")
                if koncowy: czesci.append(koncowy)
                tekst = " ".join(czesci).strip()
                if tekst: o.after(0, lambda: wyslij_tekst(tekst))
                else: o.after(0, lambda: status.config(text="🎤 nic nie usłyszałem"))
            except Exception as e:
                nagrywanie["wlaczone"] = False
                o.after(0, lambda: status.config(text=f"🎤 błąd: {e}"))
        threading.Thread(target=praca, daemon=True).start()
    def zmien_czcionke(zmiana):
        czcionka["rozmiar"] = max(10, min(22, czcionka["rozmiar"] + zmiana))
        status.config(text=f"🔤 czcionka {czcionka['rozmiar']}")
    def eksportuj():
        czat = biezacy_czat()
        tekst = "\n".join(f"{k}: {t}" for k, t, *_ in czat["wiadomosci"]) if czat else ""
        open(os.path.join(os.path.expanduser("~"), "Desktop", "czat-mikromega.txt"), "w", encoding="utf-8").write(tekst)
        status.config(text="💾 zapisane na Pulpicie")
    for napis, akcja in [("A-", lambda: zmien_czcionke(-1)), ("A+", lambda: zmien_czcionke(1)), ("💾", eksportuj),
                         ("🔊", lambda: glos.update(wlaczony=not glos["wlaczony"])), ("🎤", mikrofon)]:
        tk.Button(ramka, text=napis, command=akcja, bg=POLE, fg=TEKST, relief="flat", font=("Segoe UI", 13), cursor="hand2", activebackground="#3a3a3a").pack(side="right", padx=2)
    tk.Button(ramka, text="↑", command=wyslij, bg="white", fg="black", relief="flat", font=("Segoe UI", 16, "bold"), cursor="hand2", width=3).pack(side="right", padx=9, pady=8, ipady=3)
    tk.Label(glowna, text=f"MikroMEGA {WERSJA} • update co 15 min • trening w chmurze • czaty zapisują się same", bg=TLO, fg=SZARY, font=("Segoe UI", 9)).pack(pady=(2, 10))
    pole.bind("<Return>", wyslij)
    pole.bind("<Up>", lambda e: (pole.delete(0, "end"), pole.config(fg=TEKST), pole.insert(0, ostatnie["pytanie"])))
    o.bind("<Control-k>", lambda e: nowy_czat())
    odswiez_sidebar()
    o.after(300, pole.focus_force)
    zywe_uczenie(o, status)
    sprawdz_mozg_i_aplikacje(o, status)
    status_chmury(o, chmura_info, pasek_update)
    preload_glosu()
    o.mainloop()






