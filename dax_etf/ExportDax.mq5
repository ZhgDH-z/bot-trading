//+------------------------------------------------------------------+
//|                                                   ExportDax.mq5    |
//|  Script : exporte l'historique 15 minutes (M15) des ETF allemands   |
//|  cotes a Wall Street (DAX, EWG), et la fiche technique de chaque symbole (taille du     |
//|  contrat, pas de prix, spread, swaps, horaires de seance), en CSV   |
//|  dans MQL5\Files\export_dax\.                                   |
//|  Ne passe AUCUN ordre et ne touche pas au robot en demo.           |
//|  Utilisation : double-clic dans le Navigateur (Scripts).           |
//+------------------------------------------------------------------+
#property copyright "Bot trading - projet aurele"
#property version   "1.00"

// Plusieurs noms possibles selon le broker : le premier qui existe est pris.
input string   InpCandidates = "DAX;EWG;DE40"; // ETF Allemagne cotes a Wall Street (+ fiche DE40 pour comparaison)
input datetime InpFrom       = D'2016.01.01';

string FindSymbol(string list)
  {
   string c[];
   int n = StringSplit(list, '|', c);
   bool custom;
   for(int i = 0; i < n; i++)
      if(SymbolExist(c[i], custom))
         return c[i];
   return "";
   // recherche large dans tous les symboles du serveur
   for(int k = 0; k < SymbolsTotal(false); k++)
     {
      string s = SymbolName(k, false);
      if(StringFind(s, StringSubstr(c[0], 0, 3)) == 0 && StringFind(s, "USD") > 0)
         return s;
     }
   return "";
  }

void WriteSpecs(string sym)
  {
   int h = FileOpen("export_dax\\" + sym + "_specs.csv", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   if(h == INVALID_HANDLE)
      return;
   FileWrite(h, "champ", "valeur");
   FileWrite(h, "symbole", sym);
   FileWrite(h, "description", SymbolInfoString(sym, SYMBOL_DESCRIPTION));
   FileWrite(h, "devise_profit", SymbolInfoString(sym, SYMBOL_CURRENCY_PROFIT));
   FileWrite(h, "digits", (long)SymbolInfoInteger(sym, SYMBOL_DIGITS));
   FileWrite(h, "point", DoubleToString(SymbolInfoDouble(sym, SYMBOL_POINT), 8));
   FileWrite(h, "taille_contrat", DoubleToString(SymbolInfoDouble(sym, SYMBOL_TRADE_CONTRACT_SIZE), 4));
   FileWrite(h, "tick_size", DoubleToString(SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE), 8));
   FileWrite(h, "tick_value", DoubleToString(SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE), 8));
   FileWrite(h, "volume_min", DoubleToString(SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN), 4));
   FileWrite(h, "volume_pas", DoubleToString(SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP), 4));
   FileWrite(h, "volume_max", DoubleToString(SymbolInfoDouble(sym, SYMBOL_VOLUME_MAX), 4));
   FileWrite(h, "spread_actuel_points", (long)SymbolInfoInteger(sym, SYMBOL_SPREAD));
   FileWrite(h, "stops_level_points", (long)SymbolInfoInteger(sym, SYMBOL_TRADE_STOPS_LEVEL));
   FileWrite(h, "swap_achat", DoubleToString(SymbolInfoDouble(sym, SYMBOL_SWAP_LONG), 4));
   FileWrite(h, "swap_vente", DoubleToString(SymbolInfoDouble(sym, SYMBOL_SWAP_SHORT), 4));
   FileWrite(h, "swap_mode", (long)SymbolInfoInteger(sym, SYMBOL_SWAP_MODE));
   FileWrite(h, "mode_trading", (long)SymbolInfoInteger(sym, SYMBOL_TRADE_MODE));
   FileWrite(h, "marge_initiale", DoubleToString(SymbolInfoDouble(sym, SYMBOL_MARGIN_INITIAL), 4));
   string jours[] = {"dim", "lun", "mar", "mer", "jeu", "ven", "sam"};
   for(int d = 0; d < 7; d++)
     {
      datetime f, t;
      string txt = "";
      for(uint k = 0; k < 10 && SymbolInfoSessionTrade(sym, (ENUM_DAY_OF_WEEK)d, k, f, t); k++)
         txt += StringFormat("%s-%s ", TimeToString(f, TIME_MINUTES), TimeToString(t, TIME_MINUTES));
      FileWrite(h, "seance_" + jours[d], txt == "" ? "fermee" : txt);
     }
   FileClose(h);
  }

void OnStart()
  {
   string groups[];
   int n = StringSplit(InpCandidates, ';', groups);
   for(int i = 0; i < n && !IsStopped(); i++)
     {
      string sym = FindSymbol(groups[i]);
      if(sym == "" || !SymbolSelect(sym, true))
        {
         PrintFormat("[ExportDax] aucun symbole trouve pour %s", groups[i]);
         continue;
        }
      WriteSpecs(sym);
      Comment(StringFormat("Export M15 %s (%d/%d)... ne ferme pas MT5", sym, i + 1, n));
      MqlRates r[];
      int got = -1;
      for(int k = 0; k < 120 && !IsStopped(); k++)
        {
         got = CopyRates(sym, PERIOD_M15, InpFrom, TimeCurrent(), r);
         if(got > 0 && SeriesInfoInteger(sym, PERIOD_M15, SERIES_SYNCHRONIZED))
            break;
         Sleep(1000);
        }
      if(got <= 0)
        {
         PrintFormat("[ExportDax] %s : pas de donnees (%d)", sym, GetLastError());
         continue;
        }
      int h = FileOpen("export_dax\\" + sym + "_M15.csv", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
      if(h == INVALID_HANDLE)
         continue;
      int digits = (int)SymbolInfoInteger(sym, SYMBOL_DIGITS);
      FileWrite(h, "time", "open", "high", "low", "close", "tick_volume", "spread_points");
      for(int j = 0; j < got; j++)
         FileWrite(h, TimeToString(r[j].time, TIME_DATE | TIME_MINUTES),
                   DoubleToString(r[j].open, digits), DoubleToString(r[j].high, digits),
                   DoubleToString(r[j].low, digits), DoubleToString(r[j].close, digits),
                   (long)r[j].tick_volume, r[j].spread);
      FileClose(h);
      PrintFormat("[ExportDax] %s : %d bougies depuis %s", sym, got, TimeToString(r[0].time));
     }
   Comment("");
   Print("[ExportDax] termine. Fichiers dans MQL5\\Files\\export_dax");
  }
//+------------------------------------------------------------------+
