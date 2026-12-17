"""Journal des trades REELS de la demo DayTrader v1.06 (lecture seule du PC).

Entree : copie du dossier du terminal MT5 (MQL5/Files/DayTrader/{journal.csv,etat.txt,outbox,archive},
MQL5/Logs/*.log, logs/*.log). Sortie : trades.json, jours.json, evenements.json, etat.json.
Usage : python journal_demo.py <dossier_terminal> <dossier_sortie>
Heures en heure de Paris. Le serveur MetaQuotes-Demo est en UTC+2 (UTC+3 quand New York est a l'heure d'ete).
"""
import csv, json, re, sys, glob, os
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

PARIS, NY, UTC = ZoneInfo("Europe/Paris"), ZoneInfo("America/New_York"), ZoneInfo("UTC")
DEBUT = date(2026, 11, 3)          # v1.06 en demo depuis le 03/11/2026 vers 2h50
def magic_ok(m):
    """Magic du robot DayTrader depuis la v1.06 : 2611VV0K (VV = version, K = ligne). Marche aussi pour les versions futures."""
    return len(m) == 8 and m.startswith("2611") and m[4:6].isdigit() and int(m[4:6]) >= 6
LIGNES = {"DAX1B": "1re bougie 15 min DAX", "ORIB": "Initial Balance or", "ORTEND": "Tendance or",
          "DAXST": "Supertrend DAX", "DAXBRUIT": "Zone de bruit DAX",
          "ORBREAK": "Cassure de canal or", "CRYPTOBRK": "Cassure de canal crypto (ETF)"}

def srv_to_paris(s):
    if not s:
        return None
    s = s.replace(".", "-")
    dt = datetime.strptime(s[:19] if len(s) > 16 else s, "%Y-%m-%d %H:%M:%S" if len(s) > 16 else "%Y-%m-%d %H:%M")
    off = 3 if datetime(dt.year, dt.month, dt.day, 12, tzinfo=NY).dst() else 2
    return (dt - timedelta(hours=off)).replace(tzinfo=UTC).astimezone(PARIS).replace(tzinfo=None)

def kv(path):
    d = {}
    with open(path, encoding="cp1252", errors="replace") as f:
        for line in f:
            if "=" in line:
                k, v = line.rstrip("\r\n").split("=", 1)
                d[k] = v
    return d

def num(x):
    try:
        return float(str(x).replace("+", ""))
    except (TypeError, ValueError):
        return None

def semaine(d):
    lundi = d - timedelta(days=d.weekday())
    return f"S{d.isocalendar()[1]} (lun. {lundi:%d/%m})"

def main(term, out):
    files = os.path.join(term, "MQL5", "Files", "DayTrader")
    evts = []
    for p in glob.glob(os.path.join(files, "outbox", "*.txt")) + glob.glob(os.path.join(files, "archive", "*.txt")):
        d = kv(p)
        d["_fichier"] = os.path.basename(p)
        evts.append(d)

    ouv = {e["position"]: e for e in evts if e.get("type") == "OUVERTURE"}
    fer = {e["position"]: e for e in evts if e.get("type") == "FERMETURE"}

    # journal.csv du robot : la reference pour les trades fermes
    jr = {}
    jp = os.path.join(files, "journal.csv")
    if os.path.exists(jp):
        with open(jp, encoding="cp1252", errors="replace") as f:
            for r in csv.DictReader(f, delimiter=";"):
                jr[r["position"]] = r

    # corrections.csv (a cote du script) : positions fermees au stop pendant que MT5 etait ferme,
    # absentes de journal.csv ; resultat lu dans les lignes « bilan. » des fichiers du robot
    corr = {}
    cp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrections.csv")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter=";"):
                corr[r["position"]] = r

    trades = []
    for pos in sorted(set(ouv) | set(fer) | set(jr) | set(corr)):
        o, c, j = ouv.get(pos, {}), fer.get(pos, {}), jr.get(pos, {})
        if not o and not j and pos in corr and corr[pos].get("ouverture_paris"):
            # trade entier ouvert ET ferme pendant que MT5 etait ferme (ordre limite execute sur le serveur)
            k = corr[pos]
            o = {"heure_paris": k["ouverture_paris"] + ":00", "symbole": k.get("symbole", ""),
                 "strategie": k.get("strategie", ""), "sens": k.get("sens", ""), "lots": k.get("lots", ""),
                 "prix": k.get("entree", ""), "stop": k.get("stop", ""), "objectif": k.get("objectif", ""),
                 "risque": k.get("risque", ""), "magic": k.get("magic", ""), "raison_entree": k.get("raison_entree", "")}
        if not j and not c and pos in corr:
            k = corr[pos]
            c = {"resultat": k["resultat"], "prix": k["sortie"], "raison_sortie": k["raison_sortie"],
                 "heure_paris": k.get("fermeture_paris", ""), "duree_min": k.get("duree_min", "")}
        if o.get("magic") and not magic_ok(o["magic"]):
            continue
        t_in = srv_to_paris(j.get("ouverture_serveur")) or (
            datetime.strptime(o["heure_paris"][:19].replace(".", "-"), "%Y-%m-%d %H:%M:%S") if o.get("heure_paris") else None)
        t_out = srv_to_paris(j.get("fermeture_serveur")) or (
            datetime.strptime(c["heure_paris"][:16].replace(".", "-"), "%Y-%m-%d %H:%M") if c.get("heure_paris") else None)
        ferme = bool(j or c)
        strat = j.get("strategie") or c.get("strategie") or o.get("strategie", "")
        risque = num(j.get("risque") or c.get("risque") or o.get("risque"))
        res = num(j.get("resultat") or c.get("resultat")) if ferme else None
        r_mult = num(j.get("resultat_R") or c.get("resultat_R")) if ferme else None
        if r_mult is None and res is not None and risque:
            r_mult = res / risque
        ref = t_in or t_out
        mg = o.get("magic") or c.get("magic") or ""
        version = f"v1.{mg[4:6]}" if magic_ok(mg) else ""
        trades.append({
            "position": pos,
            "version": version,
            "date": ref.strftime("%Y-%m-%d") if ref else "",
            "semaine": semaine(ref.date()) if ref else "",
            "ouverture": t_in.strftime("%d/%m %Hh%M") if t_in else "",
            "fermeture": t_out.strftime("%d/%m %Hh%M") if t_out else "",
            "marche": (j.get("symbole") or c.get("symbole") or o.get("symbole", "")),
            "ligne": strat,
            "ligne_nom": LIGNES.get(strat, strat),
            "sens": j.get("sens") or c.get("sens") or o.get("sens", ""),
            "lots": num(j.get("lots") or o.get("lots") or c.get("lots")),
            "entree": num(j.get("prix_entree") or c.get("prix_entree") or o.get("prix")),
            "stop": o.get("stop", ""),
            "objectif": o.get("objectif", ""),
            "sortie": num(j.get("prix_sortie") or c.get("prix")) if ferme else None,
            "risque_eur": risque,
            "resultat_eur": round(res, 2) if res is not None else None,
            "resultat_R": round(r_mult, 2) if r_mult is not None else None,
            "resultat_100": round(r_mult * 100, 2) if r_mult is not None else None,
            "issue": ("gagnant" if res > 0 else "perdant" if res < 0 else "nul") if ferme else "en cours",
            "duree_min": int(num(j.get("duree_min") or c.get("duree_min")) or 0) if ferme else None,
            "raison_entree": j.get("raison_entree") or o.get("raison_entree") or c.get("raison_entree", ""),
            "raison_sortie": (j.get("raison_sortie") or c.get("raison_sortie", "")) if ferme else "position encore ouverte",
        })
    trades.sort(key=lambda t: (t["date"], t["ouverture"]))

    # evenements : erreurs du robot, coupures de connexion, Algo Trading, rapports
    evenements = []
    def ajoute(jour, heure, typ, texte):
        evenements.append({"date": jour, "heure": heure, "type": typ, "texte": texte})
    for p in sorted(glob.glob(os.path.join(term, "MQL5", "Logs", "*.log")) + glob.glob(os.path.join(term, "logs", "2*.log"))):
        jour = os.path.basename(p)[:8]
        try:
            jd = datetime.strptime(jour, "%Y%m%d").date()
        except ValueError:
            continue
        if jd < DEBUT:
            continue
        raw = open(p, "rb").read()
        txt = raw.decode("utf-16-le", errors="replace") if raw[1:2] == b"\x00" or raw[:2] == b"\xff\xfe" else raw.decode("utf-8", errors="replace")
        relance_vue = set()
        mt5_ferme = False
        ferm_bloquee = set()
        for line in txt.splitlines():
            parts = line.split("\t")
            if len(parts) < 5:
                continue
            h, src, msg = parts[2][:5].replace(":", "h"), parts[3], parts[4]
            if jd == DEBUT and h < "02h50":
                continue
            js = jd.strftime("%Y-%m-%d")
            if "[DayTrader] ERREUR" in msg:
                m = msg.split("[DayTrader] ", 1)[1]
                if "fermeture" in m and ("10018" in m or "market closed" in m):
                    # marche ferme : le robot reessaie a chaque tick, une seule ligne par jour et par marche
                    cle = (js, m.split(" : ")[0])
                    if cle not in ferm_bloquee:
                        ferm_bloquee.add(cle)
                        ajoute(js, h, "Fermeture en attente", m.split(" : ")[0].replace("ERREUR fermeture", "Fermeture de")
                               + " impossible : marche ferme, le robot reessaie jusqu'a l'ouverture")
                    continue
                if "10027" in m or "auto trading disabled" in m:
                    m += " -> ordre refuse : le robot n'avait pas l'autorisation de trader (case Algo Trading)"
                ajoute(js, h, "Ordre refusé", m)
            elif "[DayTrader] Actif : DE40 avec DAX1B" in msg and h not in relance_vue:
                relance_vue.add(h)
                m = re.search(r"DayTrader_MT5_v(\d)(\d+)", src)
                ver = f"v{m.group(1)}.{m.group(2)}" if m else ""
                ajoute(js, h, "Robot (re)lancé", f"DayTrader {ver} actif".replace("  ", " "))
            elif src == "System" and "shutdown" in msg:
                mt5_ferme = True
                ajoute(js, h, "MT5 fermé", "PC éteint : MT5 s'est arrêté (le robot ne tourne plus jusqu'à la relance)")
            elif src == "Trades" and re.search(r"cancel #\d+ .* done", msg):
                m = re.search(r"cancel #(\d+) (buy|sell) limit ([\d.]+) (\S+)", msg)
                ajoute(js, h, "Ordre annulé", (f"ordre {m.group(1)} ({'achat' if m.group(2) == 'buy' else 'vente'} limite {m.group(3)} lot {m.group(4)}) annulé, jamais exécuté" if m else msg))
            elif src == "Terminal" and "exit with code" in msg:
                mt5_ferme = True
                ajoute(js, h, "MT5 fermé", "MT5 a été fermé (le robot ne tourne plus jusqu'à la relance)")
            elif src == "Network" and "disconnected" in msg:
                if not mt5_ferme:
                    ajoute(js, h, "Coupure", "MT5 déconnecté du serveur (PC en veille ou Internet coupé)")
            elif "ordre limite pose" in msg:
                ajoute(js, h, "Ordre en attente", msg.split("[DayTrader] ", 1)[1])
            elif "[DayTrader] COUPE-CIRCUIT" in msg:
                ajoute(js, h, "Coupe-circuit", "Coupe-circuit actif : le robot ne prend plus aucun trade")
            elif src == "Network" and "authorized on" in msg:
                mt5_ferme = False
                ajoute(js, h, "Connexion", "MT5 connecté au serveur démo")
            elif src == "Experts" and "automated trading is" in msg:
                ajoute(js, h, "Algo Trading", "Algo Trading activé" if "enabled" in msg else "Algo Trading COUPÉ : le robot ne peut plus trader")
            elif "[Analyse]" in msg and "RAPPORT" in msg:
                ajoute(js, h, "Rapport", msg.split("[Analyse] ", 1)[1])
    # une connexion juste apres une autre (meme minute) = doublon
    ded, vu = [], set()
    for e in sorted(evenements, key=lambda e: (e["date"], e["heure"])):
        k = (e["date"], e["heure"], e["type"], "" if e["type"] == "Connexion" else e["texte"])
        if k not in vu:
            vu.add(k); ded.append(e)
    evenements = ded

    # jours suivis (lun-ven depuis le debut), meme sans trade
    aujourdhui = datetime.now(PARIS).date()
    jours, d = [], DEBUT
    while d <= aujourdhui:
        if d.weekday() < 5:
            js = d.strftime("%Y-%m-%d")
            refus = sum(1 for e in evenements if e["date"] == js and e["type"] == "Ordre refusé")
            coup = sum(1 for e in evenements if e["date"] == js and e["type"] == "Coupure")
            notes = []
            if refus: notes.append(f"{refus} ordre(s) refusé(s)")
            if coup: notes.append(f"{coup} coupure(s) de connexion")
            fer = sum(1 for e in evenements if e["date"] == js and e["type"] == "MT5 fermé")
            if fer: notes.append(f"MT5 fermé {fer} fois")
            jours.append({"date": js, "semaine": semaine(d), "note": ", ".join(notes) or "RAS"})
        d += timedelta(days=1)

    etat = {}
    ep = os.path.join(files, "etat.txt")
    if os.path.exists(ep):
        etat = kv(ep)
    etat_rows = [{
        "maj_journal": datetime.now(PARIS).strftime("%d/%m/%Y %Hh%M"),
        "maj_robot": (datetime.strptime(etat["maj_paris"][:16].replace(".", "-"), "%Y-%m-%d %H:%M").strftime("%d/%m à %Hh%M") if etat.get("maj_paris") else ""),
        "capital": num(etat.get("capital")),
        "variation_jour": num(etat.get("variation_capital_jour")),
        "coupe_circuit": etat.get("coupe_circuit", ""),
        "entrees_autorisees": etat.get("entrees_autorisees", ""),
        # compte ligne par ligne : plusieurs lignes peuvent avoir la meme cle (ex. CRYPTOBRK sur FBTC et ETHE)
        "positions_ouvertes": (sum(1 for l in open(ep, encoding="cp1252", errors="replace")
                                   if l.startswith("position.") and "aucune" not in l) if os.path.exists(ep) else 0),
    }]

    os.makedirs(out, exist_ok=True)
    cols = {"trades": ["position", "version", "date", "semaine", "ouverture", "fermeture", "marche", "ligne", "ligne_nom", "sens", "lots",
                       "entree", "stop", "objectif", "sortie", "risque_eur", "resultat_eur", "resultat_R", "resultat_100",
                       "issue", "duree_min", "raison_entree", "raison_sortie"],
            "jours": ["date", "semaine", "note"], "evenements": ["date", "heure", "type", "texte"],
            "etat": list(etat_rows[0].keys())}
    # CSV : la 1re ligne nomme les colonnes, meme quand il n'y a encore aucun trade
    for name, rows in [("trades", trades), ("jours", jours), ("evenements", evenements), ("etat", etat_rows)]:
        with open(os.path.join(out, name + ".csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols[name])
            w.writeheader()
            for r in rows:
                w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in cols[name]})
    print(f"{len(trades)} trade(s), {len(jours)} jour(s), {len(evenements)} evenement(s)")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
