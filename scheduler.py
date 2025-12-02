import time
import requests
import schedule
import pandas as pd
from datetime import datetime
import config
from data_loader import MarketDataLoader
from app import calculate_final_score
from llm_engine import LLMAnalyst 
from portfolio_manager import PortfolioManager 

loader = MarketDataLoader()
analyst = LLMAnalyst() 
trader = PortfolioManager()

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    try:
        requests.post(url, json=payload)
    except:
        pass

def job():
    macro_data = loader.fetch_macro_data()
    macro_score = 50
    if 'DXY' in macro_data:
        dxy = macro_data['DXY'].iloc[-1]
        if dxy['close'] < dxy['EMA_50']:
            macro_score = 80
            if dxy['Slope'] < 0: macro_score = 100
        else:
            macro_score = 20
            if dxy['Slope'] > 0: macro_score = 0
            
    for coin in config.TARGET_COINS:
        data = loader.fetch_crypto_data(coin)
        
        if data:
            score, dets = calculate_final_score(data, macro_score)
            price_val = dets['Price']
            price_str = f"${price_val:,.8f}" if price_val < 0.01 else f"${price_val:,.2f}"
            
            trade_log = None
            if score >= config.ALERT_SCORE_BUY:
                trade_log = trader.execute_buy(coin, price_val, score)
            elif score <= config.ALERT_SCORE_SELL:
                trade_log = trader.execute_sell(coin, price_val, score)
                
            if trade_log:
                ai_commentary = analyst.generate_analysis(coin, price_str, score, dets, macro_score)
                msg = (
                    f"🤖 **AUTO-TRADING ALERT**\n"
                    f"{trade_log}\n"
                    f"Score: {score:.1f}/100\n"
                    f"------------------------\n"
                    f"🧠 **AI Insight:**\n{ai_commentary}\n"
                    f"------------------------\n"
                    f"📊 Val: {dets['Valuation']:.0f} | 📈 Trend: {dets['Trend']:.0f} | 🌍 Macro: {macro_score}"
                )
                send_telegram_message(msg)

if __name__ == "__main__":
    send_telegram_message("🤖 **Auto-Trader Online.**")
    job() 
    schedule.every(config.CHECK_INTERVAL_SECONDS).seconds.do(job)
    
    while True:
        schedule.run_pending()
        time.sleep(1)