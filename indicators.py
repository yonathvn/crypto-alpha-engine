import pandas as pd
import pandas_ta as ta

def resample_to_3d(df_daily):
    if not isinstance(df_daily.index, pd.DatetimeIndex):
        df_daily.index = pd.to_datetime(df_daily['timestamp'], unit='ms')

    logic = {
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum'
    }
    
    df_3d = df_daily.resample('3D').apply(logic)
    df_3d.dropna(inplace=True)
    return df_3d

def calculate_technical_indicators(df):
    df['EMA_21'] = df.ta.ema(length=21)
    df['EMA_55'] = df.ta.ema(length=55)
    df['RSI'] = df.ta.rsi(length=14)
    df['ATR'] = df.ta.atr(length=14)
    df.dropna(inplace=True)
    return df

def calculate_macro_indicators(df_macro):
    df_macro['EMA_50'] = df_macro.ta.ema(length=50)
    df_macro['Slope'] = df_macro['close'].diff(periods=5) 
    return df_macro