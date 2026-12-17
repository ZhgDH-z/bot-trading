//+------------------------------------------------------------------+
//| ListeCrypto.mq5 : liste les symboles du serveur qui ressemblent    |
//| a de la crypto (BTC, XBT, ETH, Bitcoin, dossier Crypto).           |
//| Ecrit MQL5\Files\export_crypto\liste_symboles.csv. Aucun ordre.    |
//+------------------------------------------------------------------+
#property copyright "Bot trading - projet aurele"
#property version   "1.00"
void OnStart()
  {
   int h = FileOpen("export_crypto\\liste_symboles.csv", FILE_WRITE | FILE_CSV | FILE_ANSI, ',');
   FileWrite(h, "symbole", "chemin", "description", "mode_trading");
   int n = SymbolsTotal(false), found = 0;
   for(int k = 0; k < n; k++)
     {
      string s = SymbolName(k, false);
      string p = SymbolInfoString(s, SYMBOL_PATH), d = SymbolInfoString(s, SYMBOL_DESCRIPTION);
      string all = s + " " + p + " " + d;
      StringToUpper(all);
      if(StringFind(all, "BTC") >= 0 || StringFind(all, "XBT") >= 0 || StringFind(all, "ETH") >= 0 ||
         StringFind(all, "BITCOIN") >= 0 || StringFind(all, "CRYPTO") >= 0)
        {
         FileWrite(h, s, p, d, (long)SymbolInfoInteger(s, SYMBOL_TRADE_MODE));
         PrintFormat("[ListeCrypto] %s | %s | %s", s, p, d);
         found++;
        }
     }
   FileWrite(h, "total_symboles_serveur", n);
   FileClose(h);
   PrintFormat("[ListeCrypto] %d symboles crypto sur %d", found, n);
  }
