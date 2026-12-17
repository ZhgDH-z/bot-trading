"""DAX fantome (demande d'aurele le 19/11/2026) : rejoue les lignes DAX1B et DAXST du robot v1.13 sur les vrais prix
du DE40 (bougies 15 min de MetaQuotes-Demo, heure serveur = Paris + 1 h), alors que le DE40 n'est pas tradable chez ce broker.
Regles recopiees de DayTrader_MT5_v113.mq5 (ProcessDax1B, ProcessDaxSt, SuperTrendSignal, Spreadok).
Mise : MISE EUR de risque par trade (1 R = distance du stop), a l'achat comme a la vente.
Bougies = prix BID ; l'achat paie l'ecart (spread de la bougie d'entree), la vente aussi a la sortie.
Non simule : perte max du jour (600 EUR), coupe-circuit, garde-fou « spread anormal » (v1.04 D).
Usage : python3 -I dax_fantome.py <fichier(s) DE40 M15 csv ...> [--depuis AAAA-MM-JJ] [--mise 200] [--sortie dossier]"""
import sys, os, argparse, numpy as np, pandas as pd

def charge(fichiers):
    d = pd.concat([pd.read_csv(f) for f in fichiers])
    d["time"] = pd.to_datetime(d["time"], format="%Y.%m.%d %H:%M")
    d = d.drop_duplicates("time", keep="last").sort_values("time").set_index("time")
    d["sp"] = d.spread_points.astype(float) * 0.01          # point DE40 = 0,01
    d["hm"] = d.index.hour * 100 + d.index.minute; d["day"] = d.index.normalize()
    # bougies jour (comme PERIOD_D1 du broker) -> ATR Wilder 14 d'hier, tendance 20 jours d'hier
    g = d.groupby("day").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    pc = g.c.shift(); tr = pd.concat([g.h - g.l, (g.h - pc).abs(), (g.l - pc).abs()], axis=1).max(axis=1)
    tr.iloc[0] = g.h.iloc[0] - g.l.iloc[0]
    g["atrD"] = tr.ewm(alpha=1 / 14, adjust=False).mean().shift()
    g["trend"] = np.where(g.c.shift() > g.c.rolling(20).mean().shift(), 1, -1)
    g.loc[g.c.rolling(20).mean().shift().isna(), "trend"] = 0
    d["atrD"] = d.day.map(g.atrD); d["trend"] = d.day.map(g.trend)
    # ATR Wilder 14 des bougies 15 min + supertrend (multiplicateur 4) comme SuperTrendSignal
    h, l, c = d.high.values, d.low.values, d.close.values
    trm = np.maximum(h - l, np.maximum(np.abs(h - np.r_[c[0], c[:-1]]), np.abs(l - np.r_[c[0], c[:-1]]))); trm[0] = h[0] - l[0]
    atr = np.zeros(len(d)); a = 0.0
    for k in range(len(d)): a = trm[k] if k == 0 else a + (trm[k] - a) / 14.0; atr[k] = a
    hl = (h + l) / 2; up = hl - 4.0 * atr; dn = hl + 4.0 * atr
    fu, fd = up[0], dn[0]; dr = 1; sig = np.zeros(len(d), int)
    for k in range(1, len(d)):
        pfu, pfd, pdir = fu, fd, dr
        fu = max(up[k], pfu) if c[k - 1] > pfu else up[k]
        fd = min(dn[k], pfd) if c[k - 1] < pfd else dn[k]
        if c[k] > pfd: dr = 1
        elif c[k] < pfu: dr = -1
        sig[k] = dr if dr != pdir else 0
    d["atr15"] = atr; d["sig"] = sig
    return d

def paris(t):
    """heure serveur MetaQuotes = New York + 7 h -> heure de Paris (gere les semaines ou les changements d'heure different)"""
    t = pd.to_datetime(pd.Series(t)) - pd.Timedelta(hours=7)
    return t.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("Europe/Paris").dt.tz_localize(None)

def trade(out, ligne, side, t0, e, sl, dist, t1, x, motif, sp_in, sp_out, mise):
    # e et x sont des prix BID ; achat : entree a e + spread, sortie a x ; vente : entree a e, sortie a x + spread
    pe = e + (sp_in if side > 0 else 0); px = x + (0 if side > 0 else sp_out)
    R = side * (px - pe) / dist
    out.append(dict(ligne=ligne, sens="achat" if side > 0 else "vente", entree_serveur=t0, sortie_serveur=t1,
                    prix_entree=round(pe, 2), stop=round(sl, 2), prix_sortie=round(px, 2), motif_sortie=motif,
                    R=round(R, 3), eur=round(R * mise, 2)))

def gere(d, i, side, e, sl, dist):
    """parcourt les bougies apres l'entree (bougie i) : stop, ou fermeture a l'ouverture de la bougie de 18h30"""
    day = d.day.values[i]
    for j in range(i, len(d)):
        if d.day.values[j] != day: return j, d.open.values[j], "nouveau jour"
        if d.hm.values[j] >= 1830: return j, d.open.values[j], "fin de seance 18h30"
        lo, hi, sp = d.low.values[j], d.high.values[j], d.sp.values[j]
        if side > 0 and lo <= sl: return j, min(d.open.values[j], sl), "stop"
        if side < 0 and hi + sp >= sl: return j, max(d.open.values[j] + sp, sl) - sp, "stop"
    return None, None, "en cours"

def dax1b(d, mise, out, journal):
    for day, g in d.groupby("day"):
        b = g[g.hm == 1000]; n = g[g.hm == 1015]
        if not len(b) or not len(n): continue
        o, c, hi, lo = b.open.iloc[0], b.close.iloc[0], b.high.iloc[0], b.low.iloc[0]; dA = b.atrD.iloc[0]
        J = lambda m: journal.append(dict(jour=day.date(), ligne="DAX1B", heure_paris=paris([b.index[0] + pd.Timedelta(minutes=15)]).iloc[0].strftime("%H:%M"), info=m))
        if not dA > 0 or hi - lo < 0.05 * dA or hi - lo > dA: J("1re bougie hors limites, pas de trade"); continue
        if day.dayofweek == 0: J("lundi, pas de trade (correctif v1.02)"); continue
        side = 1 if c > o else -1
        if b.trend.iloc[0] != side: J(f"bougie {'haussiere' if side > 0 else 'baissiere'} mais tendance 20 jours contraire, pas de trade"); continue
        i = d.index.get_loc(n.index[0]); e = d.open.values[i]; sp = d.sp.values[i]
        dist = (e + sp - lo) if side > 0 else (hi - e)
        if dist <= 0.02 * dA: J("stop trop proche, pas de trade"); continue
        if dist > 0.19 * dA: J(f"1re bougie trop grande (stop {dist / dA:.2f} x ATR), pas de trade (correctif v1.02)"); continue
        if sp > 0.15 * dist: J("spread trop large, pas de trade"); continue
        sl = (e + sp - dist) if side > 0 else (e + dist)
        j, x, motif = gere(d, i, side, e, sl, dist)
        if j is None: J(f"{'ACHAT' if side > 0 else 'VENTE'} ouvert a {e:.1f}, encore en cours"); continue
        trade(out, "DAX1B", side, d.index[i], e, sl, dist, d.index[j], x, motif, sp, d.sp.values[j], mise)

def daxst(d, mise, out, journal):
    pos = 0
    hm, day, sig, op = d.hm.values, d.day.values, d.sig.values, d.open.values
    for i in range(1, len(d)):
        # en position : stop pendant la bougie i-1 deja traite ; ici on traite l'ouverture de la bougie i
        if pos and (hm[i] >= 1830 or day[i] != day[i0]):
            trade(out, "DAXST", pos, d.index[i0], e, sl, dist, d.index[i], op[i], "fin de seance 18h30", sp0, d.sp.values[i], mise); pos = 0
        if day[i - 1] != day[i]: 
            if pos: pass
            continue
        s = sig[i - 1]
        if s != 0 and d.atr15.values[i - 1] > 0:
            if pos and s == pos: pass
            else:
                if pos:
                    trade(out, "DAXST", pos, d.index[i0], e, sl, dist, d.index[i], op[i], "retournement du supertrend", sp0, d.sp.values[i], mise); pos = 0
                if 1000 <= hm[i - 1] < 1815 and hm[i] < 1815:
                    dist = 1.5 * d.atr15.values[i - 1]; sp0 = d.sp.values[i]
                    if sp0 <= 0.15 * dist:
                        pos = s; i0 = i; e = op[i]; sl = (e + sp0 - dist) if pos > 0 else (e + dist)
        # stop pendant la bougie i
        if pos:
            lo, hi, sp = d.low.values[i], d.high.values[i], d.sp.values[i]
            if pos > 0 and lo <= sl: trade(out, "DAXST", pos, d.index[i0], e, sl, dist, d.index[i], min(op[i], sl) if i != i0 else sl, "stop", sp0, sp, mise); pos = 0
            elif pos < 0 and hi + sp >= sl: trade(out, "DAXST", pos, d.index[i0], e, sl, dist, d.index[i], (max(op[i] + sp, sl) if i != i0 else sl) - sp, "stop", sp0, sp, mise); pos = 0
    if pos: journal.append(dict(jour=pd.Timestamp(day[i0]).date(), ligne="DAXST", heure_paris=paris([d.index[i0]]).iloc[0].strftime("%H:%M"),
                                info=f"{'ACHAT' if pos > 0 else 'VENTE'} ouvert a {e:.1f}, encore en cours"))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("fichiers", nargs="+"); ap.add_argument("--depuis", default="2022-06-01")
    ap.add_argument("--mise", type=float, default=200.0); ap.add_argument("--sortie", default=".")
    a = ap.parse_args()
    d = charge(a.fichiers); out, journal = [], []
    dax1b(d, a.mise, out, journal); daxst(d, a.mise, out, journal)
    T = pd.DataFrame(out)
    T = T[T.entree_serveur >= pd.Timestamp(a.depuis)].sort_values("entree_serveur")
    for c in ("entree", "sortie"):
        T[f"{c}_paris"] = paris(T[f"{c}_serveur"]).dt.strftime("%d/%m/%Y %H:%M")
    T["jour"] = paris(T.entree_serveur).dt.strftime("%Y-%m-%d")
    J = pd.DataFrame(journal); J = J[pd.to_datetime(J.jour) >= pd.Timestamp(a.depuis)] if len(J) else J
    cols = ["jour", "ligne", "sens", "entree_paris", "sortie_paris", "prix_entree", "stop", "prix_sortie", "motif_sortie", "R", "eur"]
    T[cols].to_csv(os.path.join(a.sortie, "dax_fantome_trades.csv"), index=False)
    J.to_csv(os.path.join(a.sortie, "dax_fantome_journal.csv"), index=False)
    jours = T.groupby("jour").agg(trades=("eur", "size"), gagnants=("eur", lambda x: int((x > 0).sum())),
                                  perdants=("eur", lambda x: int((x <= 0).sum())), eur=("eur", "sum")).round(2)
    jours.to_csv(os.path.join(a.sortie, "dax_fantome_jours.csv"))
    print(f"derniere bougie : {d.index[-1]} (serveur)"); print(T[cols].tail(15).to_string(index=False)); print(jours.tail(10).to_string())
    if len(J): print(J.tail(10).to_string(index=False))

if __name__ == "__main__":
    main()
