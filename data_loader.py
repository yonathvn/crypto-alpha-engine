import ccxt
import yfinance as yf
import pandas as pd
import config
from indicators import resample_to_3d, calculate_technical_indicators, calculate_macro_indicators
from valuation import FairValueModel
from scraper import NewsScraper
from onchain import BitqueryClient
from sentiment_engine import FinBERTEngine

class MarketDataLoader:
    def __init__(self):
        self.exchange = ccxt.indodax({
            'enableRateLimit': True, 
        })
        self.valuation_model = FairValueModel()
        self.scraper = NewsScraper()
        self.onchain = BitqueryClient()
        self.ai = FinBERTEngine()
        self.usdt_idr_data = None 

    def get_usdt_idr_rate(self):
        if self.usdt_idr_data is not None:
            return self.usdt_idr_data
            
        try:
            ohlcv = self.exchange.fetch_ohlcv('USDT/IDR', config.TIMEFRAME_FETCH, limit=config.LIMIT_HISTORY)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            self.usdt_idr_data = df
            return df
        except:
            return None

    def fetch_crypto_data(self, symbol):
        is_idr_pair = '/IDR' in symbol
        
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, config.TIMEFRAME_FETCH, limit=config.LIMIT_HISTORY)
            if not ohlcv: return None

            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            if is_idr_pair:
                df_kurs = self.get_usdt_idr_rate()
                if df_kurs is not None:
                    common_index = df.index.intersection(df_kurs.index)
                    df = df.loc[common_index]
                    kurs = df_kurs.loc[common_index]
                    
                    df['open'] = df['open'] / kurs['close']
                    df['high'] = df['high'] / kurs['close']
                    df['low'] = df['low'] / kurs['close']
                    df['close'] = df['close'] / kurs['close']
            
            df_3d = resample_to_3d(df)
            df_final = calculate_technical_indicators(df_3d)
            
            val_score = 50
            if 'BTC' in symbol:
                _, val_score = self.valuation_model.calculate_log_regression_bands(df)
            else:
                _, val_score = self.valuation_model.calculate_altcoin_valuation(df)
                
            onchain_score = self.onchain.get_onchain_score(symbol)
            articles = self.scraper.get_articles(symbol)
            sentiment_score = self.ai.calculate_aggregate_sentiment(articles)
            
            return {
                'dataframe': df_final,
                'valuation_score': val_score,
                'onchain_score': onchain_score,
                'sentiment_score': sentiment_score
            }
            
        except:
            return None

    def fetch_macro_data(self):
        macro_data = {}
        for name, ticker in config.MACRO_SYMBOLS.items():
            try:
                hist = yf.Ticker(ticker).history(period="2y", interval="1wk")
                if not hist.empty:
                    if hist.index.tz is not None:
                        hist.index = hist.index.tz_localize(None)
                    
                    hist = hist[['Close', 'Volume']].rename(columns={'Close': 'close', 'Volume': 'volume'})
                    macro_data[name] = calculate_macro_indicators(hist)
            except: 
                continue
        return macro_data