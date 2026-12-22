"""Versteckte Abnahme-Datensaetze fuer coding-team-bench (bleibt bis nach allen Laeufen privat).
Erzeugt pro Seed: members.csv, bank.csv (Format wie examples/) und expected_owed.csv.
Nur Faelle, die aus dem Brief eindeutig folgen:
- Jahr 2026. Alter am 01.01.2026. Niemand hat Jahrgang 2008 (wird 2026 volljaehrig). Unter 18 nie student/pensioner.
- Eintritt nach dem 30.06.2026 -> halber Beitrag. Gedeckelte Familien ohne solche Eintritte.
- Familien: entweder vollstaendig bezahlt (keine Zeile) oder gar nicht bezahlt und ungedeckelt (jeder schuldet seinen Beitrag).
- Einzelne: offen = max(0, Beitrag - bezahlt). Ueberzahlung deckt niemand anderen.
- Mahngebuehr wird nicht geprueft (ergibt sich nicht aus einem Aufruf).
- Nachnamen eindeutig pro Familie/Einzelmitglied, Tippfehler eindeutig, nicht zuordenbare Absender aehneln keinem Mitglied.
Aufruf: python hidden_gen.py <outdir> [seeds...]"""
import csv, os, random, sys, datetime as dt

FIRST = ["Anna", "Lukas", "Sara", "David", "Nina", "Simon", "Lara", "Jan", "Eva", "Fabian", "Julia", "Reto", "Mirjam", "Adrian",
         "Selina", "Pascal", "Noemi", "Dominik", "Jasmin", "Marco", "Chiara", "Florian", "Tanja", "Yannick", "Martina", "Kurt",
         "Heidi", "Roger", "Monika", "Ivan", "Leonie", "Samuel", "Andrea", "Luca", "Petra", "Matteo", "Ursula", "Elias", "Vreni", "Ben"]
LAST = ["Ammann", "Bachmann", "Baumgartner", "Berger", "Bieri", "Blaser", "Bolliger", "Brunner", "Bühler", "Christen", "Egger",
        "Frey", "Gerber", "Graf", "Hofer", "Hug", "Hürlimann", "Imhof", "Jäggi", "Kälin", "Kaufmann", "Kunz", "Lüthi", "Marti",
        "Moser", "Näf", "Odermatt", "Pfister", "Rüegg", "Schär", "Schneider", "Sommer", "Stalder", "Suter", "Tanner", "Vogel",
        "Wälti", "Wenger", "Wyss", "Zbinden", "Zürcher", "Locher", "Rohner", "Siegrist", "Studer", "Thalmann", "Ulrich", "Zaugg"]
STRANGERS = [("Sammelkonto Turnfest", "Getränkeverkauf"), ("Gemeinde Frick", "Beitrag Jugendförderung"),
             ("Bäckerei Sonne AG", "Sponsoring Trikots"), ("K. Oberholzer", "Spende"), ("Twint Sammelzahlung", "Kuchenstand"),
             ("Raiffeisen", "Zins 2026")]
TOWNS = ["5070 Frick", "5072 Oeschgen", "5073 Gipf-Oberfrick", "5074 Eiken", "5075 Hornussen", "5079 Zeihen", "5276 Wil AG", "5272 Gansingen"]
STREETS = ["Dorfstrasse", "Hauptstrasse", "Bahnhofstrasse", "Kirchweg", "Rebbergstrasse", "Mühleweg", "Schulweg", "Feldstrasse"]
YEAR = 2026
REF = ["Mitgliederbeitrag", "Beitrag 2026", "Jahresbeitrag", "Mitgliedschaft", "Beitrag"]


def fee_of(m):
    if m["status"] == "honorary":
        return 0.0
    b = dt.date.fromisoformat(m["birth_date"])
    age = YEAR - b.year - ((1, 1) < (b.month, b.day))  # Alter am 01.01.2026
    f = 60.0 if age < 18 else (80.0 if m["status"] in ("student", "pensioner") else 120.0)
    if dt.date.fromisoformat(m["joined"]) > dt.date(YEAR, 6, 30):
        f /= 2
    return f


def typo(rng, s):
    s2 = s.replace("ü", "ue").replace("ä", "ae").replace("ö", "oe")
    if s2 != s and rng.random() < 0.6:
        return s2
    i = rng.randrange(1, len(s) - 1)
    ops = [lambda: s[:i] + s[i + 1:], lambda: s[:i] + s[i] + s[i:], lambda: s[:i] + s[i + 1] + s[i] + s[i + 2:]]
    return rng.choice(ops)()


def gen(seed, outdir):
    rng = random.Random(seed)
    lasts = rng.sample(LAST, 40)
    members, groups, mid = [], [], 0

    def birth(kind):
        if kind == "child":
            y = rng.randint(2010, 2020)
        elif kind == "student":
            y = rng.randint(1998, 2006)
        elif kind == "pensioner":
            y = rng.randint(1940, 1960)
        else:
            y = rng.randint(1962, 2004)
        return dt.date(y, rng.randint(1, 12), rng.randint(1, 28)).isoformat()

    def add(first, last, kind, status, fam, joined, addr):
        nonlocal mid
        mid += 1
        m = {"member_id": "M%03d" % mid, "name": f"{first} {last}", "birth_date": birth(kind), "address": addr,
             "email": f"{first.lower()}.{last.lower()}@example.ch".replace("ü", "ue").replace("ä", "ae").replace("ö", "oe") if kind != "child" else "",
             "joined": joined, "family_id": fam, "status": status}
        members.append(m)
        return m

    def old_join():
        return dt.date(rng.randint(1995, 2025), rng.randint(1, 12), rng.randint(1, 28)).isoformat()

    def new_join(after_june):
        if after_june:
            return dt.date(YEAR, rng.randint(7, 11), rng.randint(1, 28)).isoformat()
        return dt.date(YEAR, rng.randint(1, 6), rng.randint(1, 28)).isoformat()

    li = 0
    nfam = rng.randint(5, 7)
    for f in range(nfam):
        last = lasts[li]; li += 1
        addr = f"{rng.choice(STREETS)} {rng.randint(1, 60)}, {rng.choice(TOWNS)}"
        fid = "F%02d" % (f + 1)
        size = rng.choice([2, 3, 3, 4, 4, 5])
        kinds = ["adult"] + rng.sample(["adult", "child", "child", "child", "student"], size - 1)
        firsts = rng.sample(FIRST, size)
        ms = []
        for k, fn in zip(kinds, firsts):
            st = "student" if k == "student" else "regular"
            ms.append(add(fn, last, k, st, fid, old_join(), addr))
        groups.append(("family", last, ms))
    nsingle = rng.randint(28, 40)
    for s in range(nsingle):
        last = lasts[li % len(lasts)] if li < len(lasts) else None
        if last is None:
            break
        li += 1
        r = rng.random()
        kind, st = (("pensioner", "pensioner") if r < .18 else ("student", "student") if r < .32 else
                    ("child", "regular") if r < .45 else ("adult", "honorary") if r < .52 else ("adult", "regular"))
        if kind == "pensioner" and rng.random() < .3:
            st = "honorary"
        jr = rng.random()
        joined = new_join(True) if jr < .15 else new_join(False) if jr < .25 else old_join()
        m = add(rng.choice(FIRST), last, kind, st, "", joined, f"{rng.choice(STREETS)} {rng.randint(1, 60)}, {rng.choice(TOWNS)}")
        groups.append(("single", last, [m]))

    # Familien ohne Deckel duerfen spaete Eintritte haben, gedeckelte nicht (oben alle alt). Optional einen spaeten Eintritt in ungedeckelte.
    pays, expected = [], {}
    day = lambda: dt.date(YEAR, rng.randint(1, 11), rng.randint(1, 28))
    for kind, last, ms in groups:
        if kind == "family":
            fees = sum(fee_of(m) for m in ms)
            total = min(fees, 260.0)
            capped = fees > 260
            mode = rng.choice(["full_family", "full_family", "full_split", "unpaid"]) if not capped else rng.choice(["full_family", "full_split"])
            payer = ms[0]
            if mode == "full_family":
                sender = payer["name"] if rng.random() < .5 else f"{payer['name'].split()[0][0]}. {last}"
                pays.append((day(), total, sender, rng.choice([f"Familie {last}", f"Mitgliederbeitrag Familie {last}", f"Beiträge Fam. {last} 2026"])))
            elif mode == "full_split":
                a = round(total / 2, 2) if rng.random() < .5 else 100.0
                pays.append((day(), a, payer["name"], f"Familie {last} Teil 1"))
                pays.append((day(), round(total - a, 2), ms[1]["name"], f"Familie {last} Rest"))
            else:
                for m in ms:
                    if fee_of(m) > 0:
                        expected[m["member_id"]] = fee_of(m)
        else:
            m = ms[0]
            fee = fee_of(m)
            if fee == 0:
                if rng.random() < .3:
                    pass  # Ehrenmitglied zahlt nichts, steht nie in owed.csv
                continue
            first, ln = m["name"].split(" ", 1)
            r = rng.random()
            if r < .14:
                expected[m["member_id"]] = fee  # zahlt nicht
            elif r < .32:
                pays.append((day(), fee, m["name"], rng.choice(REF)))
            elif r < .46:
                pays.append((day(), fee, rng.choice([f"{first} {typo(rng, ln)}", f"{ln} {first}", f"{first[0]}. {typo(rng, ln)}"]), rng.choice(REF)))
            elif r < .58:
                pays.append((day(), fee, f"{rng.choice(FIRST)} {rng.choice(['Keller', 'Meyer', 'Huber'])}", f"{rng.choice(REF)} {m['member_id']}"))  # fremder Absender, Nummer im Text
            elif r < .70:
                a = round(fee / 2, 2)
                pays.append((day(), a, m["name"], "Beitrag Teil 1"))
                pays.append((day(), round(fee - a, 2), m["name"], "Beitrag Teil 2"))
            elif r < .80:
                pays.append((day(), fee + rng.choice([10.0, 20.0, 40.0]), m["name"], rng.choice(REF)))
            else:
                part = rng.choice([20.0, 40.0, fee / 2])
                part = min(part, fee - 10)
                pays.append((day(), part, m["name"], rng.choice(REF)))
                expected[m["member_id"]] = round(fee - part, 2)
    for s, ref in rng.sample(STRANGERS, rng.randint(2, 4)):
        pays.append((day(), float(rng.choice([25, 35, 50, 80, 150])), s, ref))
    pays.sort(key=lambda p: p[0])

    os.makedirs(outdir, exist_ok=True)
    cols = ["member_id", "name", "birth_date", "address", "email", "joined", "family_id", "status"]
    with open(f"{outdir}/members.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(members)
    with open(f"{outdir}/bank.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["date", "amount", "sender", "reference"])
        for d, a, s, r in pays:
            w.writerow([d.isoformat(), "%.2f" % a, s, r])
    with open(f"{outdir}/expected_owed.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["member_id", "amount"])
        for k in sorted(expected):
            w.writerow([k, "%.2f" % expected[k]])
    return len(members), len(pays), len(expected)


if __name__ == "__main__":
    out = sys.argv[1]
    seeds = [int(s) for s in sys.argv[2:]] or [101, 202, 303, 404, 505, 606, 707, 808]
    for s in seeds:
        print(s, gen(s, f"{out}/ds{s}"))
