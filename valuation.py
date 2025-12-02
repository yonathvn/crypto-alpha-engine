import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

class FairValueModel:
    def __init__(self):
        pass

    def log_function(self, x, a, b):
        return a * np.log(x) + b

    def calculate_log_regression_bands(self, df):
        data = df.copy()
        data['day_count'] = np.arange(1, len(data) + 1)
        
        y_data = np.log(data['close'])
        x_data = data['day_count']
        
        try:
            popt, _ = curve_fit(self.log_function, x_data, y_data)
            data['log_regression_fair'] = self.log_function(x_data, *popt)
            
            residuals = y_data - data['log_regression_fair']
            std_dev = np.std(residuals)
            
            data['valuation_top'] = np.exp(data['log_regression_fair'] + (2.0 * std_dev))
            data['valuation_bottom'] = np.exp(data['log_regression_fair'] - (2.0 * std_dev))
            
            current_price = data['close'].iloc[-1]
            top = data['valuation_top'].iloc[-1]
            bottom = data['valuation_bottom'].iloc[-1]
            
            if current_price >= top: 
                score = 0
            elif current_price <= bottom: 
                score = 100
            else:
                position = (current_price - bottom) / (top - bottom)
                score = (1 - position) * 100
                
            return data, score
        except:
            return df, 50

    def calculate_altcoin_valuation(self, df):
        if len(df) < 200:
            return df, 50
            
        df['EMA_200'] = df.ta.ema(length=200)
        current_price = df['close'].iloc[-1]
        ema_val = df['EMA_200'].iloc[-1]
        
        diff_pct = (current_price - ema_val) / ema_val
        score = 50 - (diff_pct * 100)
        score = max(0, min(100, score))
        return df, score