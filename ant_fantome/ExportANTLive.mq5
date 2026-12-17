//+------------------------------------------------------------------+
//|                                               ExportANTLive.mq5 |
//|  SERVICE (tourne en fond, sans graphique). Demande d'aurele du    |
//|  20/11/2026 : verifier si l'action Anthropic (Nasdaq : ANT) existe |
//|  chez le broker, puis alimenter le journal « ANT fantome ».       |
//|  1) Cherche parmi TOUS les symboles du serveur ceux dont le nom   |
//|     vaut ANT (ou ANT.xxx) ou dont la description contient          |
//|     « Anthropic ». Ecrit MQL5\Files\export_ant\ANT_recherche.csv   |
//|     (nom, chemin, description, mode de trading, tailles...).       |
//|  2) Toutes les 5 minutes : bougies 15 min FERMEES du symbole trouve|
//|     dans MQL5\Files\export_ant\ANT_live.csv (depuis le 18/11/2026).|
//|  Si rien n'est trouve, il recherche de nouveau toutes les heures. |
//|  Ne passe AUCUN ordre et ne touche pas au robot.                  |
//|  Lancement (une fois) : Navigateur > Services > clic droit >       |
//|  Ajouter un service > ExportANTLive.                               |
//+------------------------------------------------------------------+
#property service
#property copyright "Bot trading - projet aurele"
#property version   "1.00"

input string InpDepuis = "2026.11.18 00:00";
input int    InpEveryS = 300;

string g_sym = "";

string Mode(long m)
  {
   switch((int)m)
     {
      case SYMBOL_TRADE_MODE_DISABLED:  return "0 desactive";
      case SYMBOL_TRADE_MODE_LONGONLY:  return "1 achat seulement";
      case SYMBOL_TRADE_MODE_SHORTONLY: return "2 vente seulement";
      case SYMBOL_TRADE_MODE_CLOSEONLY: return "3 fermeture seulement";
      case SYMBOL_TRADE_MODE_FULL:      return "4 complet";
     }
   return IntegerToString(m);
  }

bool Candidat(string s)
  {
   string d = SymbolInfoString(s, SYMBOL_DESCRIPTION);
   StringToUpper(d);
   if(StringFind(d, "ANTHROPIC") >= 0) return true;
   string u = s; StringToUpper(u);
   return (u == "ANT" || StringFind(u, "ANT.") == 0 || u == "ANT_US" || u == "#ANT");
  }

void Recherche()
  {
   g_sym = "";
   int n = SymbolsTotal(false);
   int h = FileOpen("export_ant\\ANT_recherche.tmp", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE) return;
   FileWrite(h, "symbole", "chemin", "description", "mode_trading", "digits", "point",
             "contrat", "volume_min", "volume_pas", "devise_profit", "symboles_total", "verifie_le");
   int found = 0;
   for(int i = 0; i < n; i++)
     {
      string s = SymbolName(i, false);
      if(!Candidat(s)) continue;
      found++;
      long m = SymbolInfoInteger(s, SYMBOL_TRADE_MODE);
      FileWrite(h, s, SymbolInfoString(s, SYMBOL_PATH), SymbolInfoString(s, SYMBOL_DESCRIPTION), Mode(m),
                SymbolInfoInteger(s, SYMBOL_DIGITS), DoubleToString(SymbolInfoDouble(s, SYMBOL_POINT), 8),
                SymbolInfoDouble(s, SYMBOL_TRADE_CONTRACT_SIZE), SymbolInfoDouble(s, SYMBOL_VOLUME_MIN),
                SymbolInfoDouble(s, SYMBOL_VOLUME_STEP), SymbolInfoString(s, SYMBOL_CURRENCY_PROFIT),
                n, TimeToString(TimeCurrent(), TIME_DATE | TIME_MINUTES));
      if(g_sym == "" || m == SYMBOL_TRADE_MODE_FULL) g_sym = s;   // on prefere un symbole tradable
     }
   if(found == 0)
      FileWrite(h, "AUCUN", "", "", "", "", "", "", "", "", "", n, TimeToString(TimeCurrent(), TIME_DATE | TIME_MINUTES));
   FileClose(h);
   FileMove("export_ant\\ANT_recherche.tmp", 0, "export_ant\\ANT_recherche.csv", FILE_REWRITE);
   Print("[ExportANTLive] recherche : ", found, " symbole(s) Anthropic sur ", n, (g_sym != "" ? " -> " + g_sym : ""));
  }

void Export()
  {
   if(g_sym == "" || !SymbolSelect(g_sym, true)) return;
   datetime now = TimeCurrent();
   if(now == 0) return;
   MqlRates r[];
   int got = CopyRates(g_sym, PERIOD_M15, StringToTime(InpDepuis), now, r);
   if(got <= 0) return;
   int h = FileOpen("export_ant\\ANT_live.tmp", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE) return;
   int digits = (int)SymbolInfoInteger(g_sym, SYMBOL_DIGITS);
   FileWrite(h, "time", "open", "high", "low", "close", "tick_volume", "spread_points");
   for(int j = 0; j < got; j++)
     {
      if(r[j].time + 15 * 60 > now) continue;      // bougie pas encore fermee
      FileWrite(h, TimeToString(r[j].time, TIME_DATE | TIME_MINUTES),
                DoubleToString(r[j].open, digits), DoubleToString(r[j].high, digits),
                DoubleToString(r[j].low, digits), DoubleToString(r[j].close, digits),
                (long)r[j].tick_volume, r[j].spread);
     }
   FileClose(h);
   FileMove("export_ant\\ANT_live.tmp", 0, "export_ant\\ANT_live.csv", FILE_REWRITE);
  }

void OnStart()
  {
   Print("[ExportANTLive] demarre");
   datetime last = 0;
   while(!IsStopped())
     {
      if(TimeLocal() - last >= 3600) { Recherche(); last = TimeLocal(); }
      Export();
      for(int k = 0; k < InpEveryS && !IsStopped(); k++) Sleep(1000);
     }
   Print("[ExportANTLive] arrete");
  }
//+------------------------------------------------------------------+
