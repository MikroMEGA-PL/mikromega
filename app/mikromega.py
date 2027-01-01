import tkinter as tk, os, json, random, re, urllib.request, urllib.parse, sys, datetime, threading, time, hashlib
from collections import defaultdict, Counter
BASE = os.path.dirname(os.path.abspath(__file__))
LICENCJA = os.path.join(BASE, "licencja.json")
UZYTE = os.path.join(os.environ.get("APPDATA", BASE), "MikroMEGA_uzyte.json")
cache_wiki = {}
model_glosu = {"model": None}
WERSJA = "MEGA 1"
TLO, BOK, POLE, BABEL, TEKST, SZARY, ZIEL = "#212121", "#171717", "#2f2f2f", "#2f2f2f", "#ececec", "#9b9b9b", "#00e65c"
KLUCZE = set()
try:
    _r = urllib.request.Request("https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/klucze.json", headers={"User-Agent": "MikroMEGA/2.0"})
    KLUCZE.update(json.loads(urllib.request.urlopen(_r, timeout=10).read().decode("utf-8")))
except: pass

def ikona(o):
    d = datetime.date.today()
    nazwa = "swieta.ico" if d.month == 12 else "halloween.ico" if d.month == 10 and d.day >= 25 else "mikromega.ico"
    plik = os.path.join(BASE, "ikony", nazwa)
    try:
        req = urllib.request.Request(f"https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/ikony/{nazwa}", headers={"User-Agent": "MikroMEGA/2.0"})
        os.makedirs(os.path.dirname(plik), exist_ok=True)
        open(plik, "wb").write(urllib.request.urlopen(req, timeout=10).read())
    except: plik = os.path.join(BASE, "ikony", "mikromega.ico")
    try: o.iconbitmap(plik)
    except: pass

def aktywacja(podglad=False):
    if os.path.exists(LICENCJA) and not podglad: return True
    wynik = {"ok": False}
    o = tk.Tk(); o.title("MikroMEGA"); o.geometry("520x580"); o.configure(bg=TLO); o.resizable(False, False); ikona(o)
    tk.Label(o, text="M", bg=TLO, fg=ZIEL, font=("Segoe UI", 64, "bold")).pack(pady=(45, 0))
    w = tk.Frame(o, bg=TLO); w.pack()
    tk.Label(w, text="MikroMEGA", bg=TLO, fg=TEKST, font=("Segoe UI", 27, "bold")).pack(side="left")
    tk.Label(w, text=f" {WERSJA} ", bg=ZIEL, fg="black", font=("Segoe UI", 11, "bold")).pack(side="left", padx=8)
    tk.Label(o, text="Wpisz klucz aktywacji", bg=TLO, fg=SZARY, font=("Segoe UI", 12)).pack(pady=14)
    pole = tk.Entry(o, bg=POLE, fg=TEKST, font=("Consolas", 16), justify="center", insertbackground=TEKST, relief="flat")
    pole.pack(fill="x", padx=70, ipady=14); pole.insert(0, "MEGA-"); pole.focus_force()
    blad = tk.Label(o, text="", bg=TLO, fg="#ff6b6b", font=("Segoe UI", 11)); blad.pack(pady=8)
    def sprawdz(e=None):
        k = pole.get().strip().upper()
        if podglad: blad.config(text="Podgląd, kod się nie spala", fg=ZIEL); return
        uzyte = set(json.load(open(UZYTE, encoding="utf-8"))) if os.path.exists(UZYTE) else set()
        if k in uzyte: blad.config(text="Ten klucz już był użyty")
        elif k in KLUCZE:
            uzyte.add(k); json.dump(sorted(uzyte), open(UZYTE, "w", encoding="utf-8"))
            json.dump({"klucz": k}, open(LICENCJA, "w", encoding="utf-8"))
            wynik["ok"] = True; o.destroy()
        else: blad.config(text="Zły klucz, sprawdź i wpisz jeszcze raz")
    tk.Button(o, text="Aktywuj", command=sprawdz, bg="white", fg="black", relief="flat",
              font=("Segoe UI", 13, "bold"), cursor="hand2").pack(fill="x", padx=70, ipady=11)
    pole.bind("<Return>", sprawdz); o.mainloop()
    return wynik["ok"]

def czysc(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-ząćęłńóśźż0-9.!? ]", " ", t.lower())).strip()

trzy, dwa, temat = defaultdict(Counter), defaultdict(Counter), []
def ucz(tekst, zapisz=True):
    if zapisz and tekst.strip():
        try:
            lokalny = os.path.join(BASE, "mozg_lokalny.txt")
            open(lokalny, "a", encoding="utf-8").write(tekst.strip() + "\n")
        except: pass
    s = czysc(tekst).split()
    for a, b, c in zip(s, s[1:], s[2:]): trzy[(a, b)][c] += 2
    for a, b in zip(s, s[1:]): dwa[a][b] += 2

def wczytaj_mozg():
    plik = os.path.join(BASE, "mozg.json")
    if os.path.exists(plik):
        try:
            import orjson
            dane = orjson.loads(open(plik, "rb").read())
        except:
            dane = json.load(open(plik, encoding="utf-8"))
        trzy.clear(); dwa.clear()
        for k, v in dane["trzy"].items():
            a, b = k.split(" ", 1); trzy[(a, b)] = Counter(v)
        for k, v in dane["dwa"].items(): dwa[k] = Counter(v)

def wczytaj_lokalny():
    lokalny = os.path.join(BASE, "mozg_lokalny.txt")
    if os.path.exists(lokalny):
        for linia in open(lokalny, encoding="utf-8"):
            ucz(linia, zapisz=False)

def sprawdz_nowy_mozg():
    def praca():
        while True:
            try:
                req = urllib.request.Request("https://raw.githubusercontent.com/MikroMEGA-PL/mikromega/main/mozg.json", headers={"User-Agent": "MikroMEGA/2.0"})
                dane = urllib.request.urlopen(req, timeout=20).read()
                plik = os.path.join(BASE, "mozg.json")
                stara = hashlib.md5(open(plik, "rb").read()).hexdigest() if os.path.exists(plik) else ""
                if hashlib.md5(dane).hexdigest() != stara:
                    open(plik, "wb").write(dane); wczytaj_mozg()
            except: pass
            time.sleep(60 * 60)
    threading.Thread(target=praca, daemon=True).start()

def doczytaj(slowo):
    if slowo in cache_wiki: return cache_wiki[slowo]
    try:
        url = "https://pl.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(slowo)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        ucz(dane.get("extract", ""))
        return dane.get("extract", "")[:220]
    except: return ""

def szukaj_wikipedia(pytanie):
    try:
        url = "https://pl.wikipedia.org/w/api.php?action=opensearch&limit=1&format=json&search=" + urllib.parse.quote(pytanie)
        req = urllib.request.Request(url, headers={"User-Agent": "MikroMEGA/2.0"})
        dane = json.loads(urllib.request.urlopen(req, timeout=8).read().decode("utf-8"))
        if len(dane) > 1 and dane[1]:
            return doczytaj(dane[1][0])
    except: pass
    return ""
def odpowiedz(pytanie):
    if pytanie.strip().endswith('?') or czysc(pytanie).split()[:2] in (['co','to'],['czym','jest'],['kto','to'],['jak','dziala']):
        opis = szukaj_wikipedia(' '.join(s for s in czysc(pytanie).split() if s not in ('co','to','jest','czym','kto','jak','dziala')))
        if opis: return '. '.join([z.strip() for z in opis.split('.') if z.strip()][:2]) + '.'
    global temat
    slowa = czysc(pytanie).split()
    temat = (temat + slowa)[-14:]
    puste = {"co","to","jest","czym","jak","dlaczego","opowiedz","o","mi","prosze","powiedz","kto","gdzie","kiedy","ile"}
    wazne = [s for s in slowa if s not in puste and len(s) > 2]
    if slowa[:2] in (["co","to"],["czym","jest"],["kto","to"]) or (slowa and slowa[0] in ("opowiedz","powiedz")):
        for s in wazne:
            opis = doczytaj(s)
            if opis:
                zdania = [z.strip() for z in opis.split(".") if z.strip()]
                ucz(pytanie)
                return ". ".join(zdania[:2]) + "."
    start = None
    for a, b in zip(wazne, wazne[1:]):
        if (a, b) in trzy: start = (a, b)
    if not start:
        znane = [s for s in wazne if s in dwa]
        if znane:
            a = znane[-1]
            start = (a, random.choice(list(dwa[a])))
    if not start:
        for s in wazne:
            opis = doczytaj(s)
            if opis:
                ucz(pytanie)
                return opis.rsplit(".", 1)[0] + "."
        ucz(pytanie)
        return "Nie znam tego jeszcze, ale właśnie się uczę. Zapytaj mnie o coś innego albo jeszcze raz za chwilę."
    zdanie, uzyte = list(start), set()
    for _ in range(26):
        opcje = trzy.get((zdanie[-2], zdanie[-1])) or dwa.get(zdanie[-1])
        if not opcje: break
        kandydaci = [k for k in opcje if (zdanie[-1], k) not in uzyte and k not in ("?",)] or list(opcje)
        nastepne = random.choices(kandydaci, weights=[opcje[k] for k in kandydaci])[0]
        uzyte.add((zdanie[-1], nastepne)); zdanie.append(nastepne)
        if nastepne.endswith((".", "!")) and len(zdanie) > 8: break
    ucz(pytanie)
    wynik = " ".join(zdanie).strip(" ?").capitalize()
    return wynik if wynik.endswith((".", "!")) else wynik + "."

if "--podglad" in sys.argv:
    aktywacja(podglad=True); sys.exit()

sprawdz_nowy_mozg()
if aktywacja():
    time.sleep(1); wczytaj_mozg(); wczytaj_lokalny()
    o = tk.Tk(); o.title(f"MikroMEGA {WERSJA}"); o.geometry("1150x760"); o.minsize(860, 560); o.configure(bg=TLO); ikona(o)
    bok = tk.Frame(o, bg=BOK, width=250); bok.pack(side="left", fill="y"); bok.pack_propagate(False)
    tk.Label(bok, text="  M  MikroMEGA", bg=BOK, fg=TEKST, font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(18, 4))
    tk.Label(bok, text=f"      {WERSJA} • mózg: {len(trzy)}", bg=BOK, fg=SZARY, font=("Segoe UI", 10)).pack(anchor="w")
    glowna = tk.Frame(o, bg=TLO); glowna.pack(side="left", fill="both", expand=True)
    gora = tk.Frame(glowna, bg=TLO); gora.pack(fill="x")
    tk.Label(gora, text=f"MikroMEGA {WERSJA}  ⌄", bg=TLO, fg=TEKST, font=("Segoe UI", 14, "bold")).pack(side="left", padx=18, pady=14)
    status = tk.Label(gora, text=f"● {len(trzy)} połączeń", bg=TLO, fg=ZIEL, font=("Segoe UI", 10)); status.pack(side="right", padx=18)
    czat = tk.Text(glowna, bg=TLO, fg=TEKST, font=("Segoe UI", 13), wrap="word", relief="flat", padx=30, pady=20, spacing3=6, cursor="arrow")
    # czat na koncu
    czat.tag_config("powitanie", foreground=TEKST, font=("Segoe UI", 26, "bold"), justify="center")
    czat.tag_config("ja", foreground=TEKST, background=BABEL, justify="right", rmargin=60, lmargin1=220, lmargin2=220, spacing1=8, spacing3=8)
    czat.tag_config("mega", foreground=TEKST, lmargin1=60, lmargin2=60, rmargin=60, spacing1=8, spacing3=4)
    czat.tag_config("przyciski", foreground=SZARY, font=("Segoe UI", 10), lmargin1=60, spacing3=14)
    ostatnie = {"pytanie": "", "odpowiedz": ""}
    def nowy_czat():
        czat.config(state="normal"); czat.delete("1.0", "end")
        czat.insert("end", "\n\n\n        W czym mogę pomóc?\n", "powitanie")
        czat.config(state="disabled")
    tk.Button(bok, text="✎  Nowy czat", command=nowy_czat, bg=BOK, fg=TEKST, relief="flat", font=("Segoe UI", 12),
              anchor="w", cursor="hand2", activebackground="#2a2a2a", activeforeground=TEKST).pack(fill="x", padx=10, pady=18, ipady=8)
    tk.Label(bok, text="  Rozmowy", bg=BOK, fg=SZARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=6)
    tk.Label(bok, text="  Zielony Superbird", bg="#2a2a2a", fg=TEKST, font=("Segoe UI", 11)).pack(fill="x", padx=10, ipady=7)
    tk.Label(bok, text="  🎤 głos • update co 2h", bg=BOK, fg=SZARY, font=("Segoe UI", 10)).pack(side="bottom", anchor="w", pady=16)

    def pisz_plynnie(tekst):
        slowa = tekst.split(" ")
        def krok(i=0):
            czat.config(state="normal")
            if i < len(slowa):
                czat.insert("end", slowa[i] + " ", "mega"); czat.see("end")
                czat.config(state="disabled"); o.after(45, krok, i + 1)
            else:
                czat.insert("end", "\n⧉ Kopiuj    ↻ Jeszcze raz    👍    👎\n", "przyciski")
                czat.config(state="disabled"); czat.see("end"); pole.focus_set()
        krok()
    def dymek(kto, tekst):
        czat.config(state="normal")
        if "W czym mogę pomóc?" in czat.get("1.0", "end"): czat.delete("1.0", "end")
        if kto == "Ty":
            czat.insert("end", f"  {tekst}  \n", "ja"); czat.config(state="disabled"); czat.see("end")
        else:
            czat.config(state="disabled"); pisz_plynnie(tekst)

    podpowiedzi = tk.Frame(glowna, bg=TLO); podpowiedzi.pack(side="bottom", pady=4)
    dol = tk.Frame(glowna, bg=TLO); dol.pack(side="bottom", fill="x", padx=70, pady=(4, 8))
    ramka = tk.Frame(dol, bg=POLE); ramka.pack(fill="x")
    tk.Label(ramka, text="  +", bg=POLE, fg=SZARY, font=("Segoe UI", 18)).pack(side="left", padx=6)
    pole = tk.Entry(ramka, bg=POLE, fg=TEKST, font=("Segoe UI", 14), insertbackground=TEKST, relief="flat")
    pole.pack(side="left", fill="x", expand=True, ipady=15)
    def wyslij_tekst(t):
        if not t: return
        ostatnie["pytanie"] = t
        status.config(text=f"● {len(trzy)} połączeń")
        dymek("Ty", t)
        def praca():
            try:
                odp = odpowiedz(t)
            except Exception as e:
                odp = f'BLAD ODPOWIEDZI: {e}'
            ostatnie["odpowiedz"] = odp
            o.after(0, lambda: dymek("Mega", odp))
        threading.Thread(target=praca, daemon=True).start()
    def wyslij(e=None):
        t = pole.get().strip(); pole.delete(0, "end"); wyslij_tekst(t)
    def mikrofon():
        status.config(text="🎤 słucham, mów...")
        def praca():
            try:
                import speech_recognition as sr
                r = sr.Recognizer()
                with sr.Microphone() as zrodlo:
                    r.adjust_for_ambient_noise(zrodlo, duration=0.4)
                    dzwiek = r.listen(zrodlo, timeout=6, phrase_time_limit=12)
                tekst = r.recognize_google(dzwiek, language="pl-PL")
                o.after(0, lambda: (pole.delete(0, "end"), pole.insert(0, tekst), wyslij()))
            except Exception as e:
                o.after(0, lambda: status.config(text=f"🎤 nie usłyszałem: {e}"))
        threading.Thread(target=praca, daemon=True).start()
    tk.Button(ramka, text="🎤", command=mikrofon, bg=POLE, fg=TEKST, relief="flat", font=("Segoe UI", 14),
              cursor="hand2", activebackground=POLE).pack(side="right", padx=2)
    tk.Button(ramka, text="↑", command=wyslij, bg="white", fg="black", relief="flat", font=("Segoe UI", 15, "bold"),
              cursor="hand2", width=3).pack(side="right", padx=8, pady=7, ipady=3)
    for tekst in ["Zielony plymouth superbird", "Opowiedz o kosmosie", "Co to jest karate?", "Opowiedz żart"]:
        tk.Button(podpowiedzi, text=tekst, command=lambda t=tekst: wyslij_tekst(t), bg=TLO, fg=SZARY, relief="solid",
                  bd=1, font=("Segoe UI", 10), cursor="hand2", activebackground=POLE, activeforeground=TEKST).pack(side="left", padx=5, ipady=5, ipadx=8)
    tk.Label(glowna, text=f"MikroMEGA {WERSJA} uczy się co 2 godziny i może się mylić.", bg=TLO, fg=SZARY, font=("Segoe UI", 9)).pack(side="bottom", pady=(0, 10))
    pole.bind("<Return>", wyslij)
    czat.pack(fill="both", expand=True); nowy_czat(); o.state("zoomed"); o.after(300, pole.focus_force); o.mainloop()












