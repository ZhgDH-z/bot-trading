import json, pandas as pd, numpy as np, sys
ROOT=sys.argv[1]
d=pd.read_csv(ROOT+'/data_m15/XAUUSD_M15.csv',parse_dates=['time'],date_format='%Y.%m.%d %H:%M').set_index('time')
d['day']=d.index.normalize()
D=d.groupby('day').agg(o=('open','first'),h=('high','max'),l=('low','min'),c=('close','last'))
tr=pd.concat([D.h-D.l,(D.h-D.c.shift()).abs(),(D.l-D.c.shift()).abs()],axis=1).max(axis=1)
D['atr']=tr.rolling(14).mean().shift(1)
days=D.index
C=json.load(open(ROOT+'/robuste/carnet_1an.json'))
K={'Or tendance du jour':0.5,'Or cassure de canal 200 bougies':0.6,'Or Initial Balance':0.5}
rows=[]
for t in C['trades']:
    if t[0]!='V107' or t[1] not in K: continue
    ex=pd.Timestamp(t[4]); srv=ex+pd.Timedelta(hours=1)
    day=srv.normalize()
    if t[1].startswith('Or cassure') and t[4][11:]=='00:00': day=(ex-pd.Timedelta(days=1)).normalize(); srv=day+pd.Timedelta(hours=23)
    if day< pd.Timestamp('2026-03-30'): continue
    g=d[d.day==day]
    if len(g)==0: continue
    last=g.index.max()
    if srv < last: continue   # sortie avant la fin de seance : pas concerne
    i=days.get_loc(day)
    if i+1>=len(days): continue
    nxt=days[i+1]
    xb=g.close.iloc[-1]; xn=D.o.loc[nxt]
    rk=K[t[1]]*D.atr.loc[day]
    delta=t[2]*(xn-xb)/rk*100
    rows.append(dict(ligne=t[1],sens='achat' if t[2]>0 else 'vente',sortie=str(srv)[:16],
        test=round(t[5]),v107_reel=round(t[5]+delta),ecart=round(delta),gap=round(xn-xb,2),sem=t[6]))
R=pd.DataFrame(rows)
pd.set_option('display.width',200); pd.set_option('display.max_rows',500)
print(R.groupby('ligne').agg(n=('test','size'),test=('test','sum'),reel=('v107_reel','sum'),ecart=('ecart','sum'),pire=('ecart','min'),mieux=('ecart','max')).to_string())
R.to_csv('/tmp/claude-0/-home-claude-bot-trading/18aec01f-8605-5845-93e2-3198a2667dce/scratchpad/or_nuit_trades.csv',index=False)
print('\nTrades or concernes depuis le 30/03/2026 :',len(R))
print('Total backtest (sortie 22h45-23h)       :',R.test.sum())
print('Total si la position passe la nuit (v1.07 reelle):',R.v107_reel.sum())
print('Ecart total :',R.ecart.sum(),' | pire nuit :',R.ecart.min(),' | meilleure :',R.ecart.max())
print('Gagnants/perdants backtest :',(R.test>0).sum(),(R.test<0).sum(),' | v107 reelle :',(R.v107_reel>0).sum(),(R.v107_reel<0).sum())
w=R.groupby('sem')[['test','v107_reel','ecart']].sum(); print(w.to_string())
