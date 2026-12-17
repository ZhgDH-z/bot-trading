//+------------------------------------------------------------------+
//|                                              ExportDE40Live.mq5 |
//|  SERVICE (tourne en fond, sans graphique) : toutes les 5 minutes, |
//|  ecrit les bougies 15 min FERMEES du DE40 des 20 derniers jours   |
//|  dans MQL5\Files\export_dax\DE40_live.csv.                        |
//|  Sert au journal « DAX fantome » (le DE40 n'est pas tradable chez |
//|  MetaQuotes-Demo). Ne passe AUCUN ordre et ne touche pas au robot.|
//|  Lancement (une seule fois) : Navigateur > Services > clic droit  |
//|  > Ajouter un service > ExportDE40Live. MT5 le relance tout seul  |
//|  a chaque demarrage.                                              |
//+------------------------------------------------------------------+
#property service
#property copyright "Bot trading - projet aurele"
#property version   "1.00"

input string InpSymbol = "DE40";
input int    InpDays   = 20;
input int    InpEveryS = 300;

void Export()
  {
   if(!SymbolSelect(InpSymbol, true))
      return;
   datetime now = TimeCurrent();
   if(now == 0)
      return;
   MqlRates r[];
   int got = CopyRates(InpSymbol, PERIOD_M15, now - InpDays * 86400, now, r);
   if(got <= 0)
      return;
   int h = FileOpen("export_dax\\DE40_live.tmp", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE)
      return;
   int digits = (int)SymbolInfoInteger(InpSymbol, SYMBOL_DIGITS);
   FileWrite(h, "time", "open", "high", "low", "close", "tick_volume", "spread_points");
   for(int j = 0; j < got; j++)
     {
      if(r[j].time + 15 * 60 > now)     // bougie pas encore fermee
         continue;
      FileWrite(h, TimeToString(r[j].time, TIME_DATE | TIME_MINUTES),
                DoubleToString(r[j].open, digits), DoubleToString(r[j].high, digits),
                DoubleToString(r[j].low, digits), DoubleToString(r[j].close, digits),
                (long)r[j].tick_volume, r[j].spread);
     }
   FileClose(h);
   FileMove("export_dax\\DE40_live.tmp", 0, "export_dax\\DE40_live.csv", FILE_REWRITE);
  }

void OnStart()
  {
   Print("[ExportDE40Live] demarre : export du DE40 toutes les ", InpEveryS, " s");
   while(!IsStopped())
     {
      Export();
      for(int k = 0; k < InpEveryS && !IsStopped(); k++)
         Sleep(1000);
     }
   Print("[ExportDE40Live] arrete");
  }
//+------------------------------------------------------------------+
