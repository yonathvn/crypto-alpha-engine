import pandas as pd
import numpy as np
import config

class Backtester:
    def __init__(self, initial_capital=1000):
        self.initial_capital = initial_capital
        
    def run_backtest(self, df_coin, df_macro):
        df = df_coin.copy()
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
            
        if 'DXY' in df_macro:
            macro_dxy = df_macro['DXY'].copy()
            if df.index.tz is None and macro_dxy.index.tz is not None:
                macro_dxy.index = macro_dxy.index.tz_localize(None)
            macro_reindexed = macro_dxy.reindex(df.index, method='ffill')
            df['dxy_close'] = macro_reindexed['close']
            df['dxy_ema'] = macro_reindexed['EMA_50']
            df['dxy_slope'] = macro_reindexed['Slope']
        else:
            df['dxy_close'] = 0; df['dxy_ema'] = 0; df['dxy_slope'] = 0

        balance = self.initial_capital
        position = 0 
        entry_price = 0 
        highest_price_since_entry = 0 
        equity_history = []
        
        STOP_LOSS_PCT = 0.05
        TRAILING_STOP_PCT = 0.15
        
        for i in range(len(df)):
            row = df.iloc[i]
            current_price = row['close']
            
            val_score = 50
            if 'EMA_200' in df.columns and row['EMA_200'] > 0:
                diff = (current_price - row['EMA_200']) / row['EMA_200']
                val_score = 50 - (diff * 100)
                val_score = max(0, min(100, val_score))
            
            macro_score = 50
            if row['dxy_close'] > 0:
                if row['dxy_close'] < row['dxy_ema']:
                    macro_score = 80
                    if row['dxy_slope'] < 0: macro_score = 100
                else:
                    macro_score = 20
                    if row['dxy_slope'] > 0: macro_score = 0
            
            trend_score = 0
            if current_price > row['EMA_55']: trend_score += 60
            if current_price > row['EMA_21']: trend_score += 20
            if 40 <= row['RSI'] <= 70: trend_score += 20
            trend_score = min(100, trend_score)
            
            sentiment_score = 50
            
            final_score = (val_score * 0.35) + (macro_score * 0.35) + (trend_score * 0.30)
            
            if position > 0:
                if current_price > highest_price_since_entry:
                    highest_price_since_entry = current_price
                
                price_drop_from_entry = (entry_price - current_price) / entry_price
                if price_drop_from_entry >= STOP_LOSS_PCT:
                    balance = position * current_price
                    position = 0
                    entry_price = 0
                    highest_price_since_entry = 0
                
                elif highest_price_since_entry > 0:
                    drop_from_peak = (highest_price_since_entry - current_price) / highest_price_since_entry
                    if drop_from_peak >= TRAILING_STOP_PCT:
                        balance = position * current_price
                        position = 0
                        entry_price = 0
                        highest_price_since_entry = 0

            if position == 0:
                if final_score >= 80:
                    position = balance / current_price 
                    entry_price = current_price
                    highest_price_since_entry = current_price
                    balance = 0
            elif position > 0:
                if final_score <= 40:
                    balance = position * current_price 
                    position = 0
                    entry_price = 0
                    highest_price_since_entry = 0
                
            current_equity = balance + (position * current_price)
            equity_history.append(current_equity)
            
        df['Equity'] = equity_history
        total_return = ((equity_history[-1] - self.initial_capital) / self.initial_capital) * 100
        buy_hold_return = ((df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0]) * 100
        
        return {
            'dataframe': df,
            'final_balance': equity_history[-1],
            'total_return': total_return,
            'buy_hold_return': buy_hold_return,
            'initial_capital': self.initial_capital
        }