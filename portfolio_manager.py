import pandas as pd
import json
import os
from datetime import datetime
import config

class PortfolioManager:
    def __init__(self):
        self.history_file = 'trade_history.csv'
        self.status_file = 'portfolio_status.json'
        self._init_storage()

    def _init_storage(self):
        if not os.path.exists(self.history_file):
            df = pd.DataFrame(columns=['Date', 'Action', 'Asset', 'Price', 'Score', 'PnL', 'Balance'])
            df.to_csv(self.history_file, index=False)
            
        if not os.path.exists(self.status_file):
            initial_state = {
                "balance": 1000,
                "holdings": {}
            }
            with open(self.status_file, 'w') as f:
                json.dump(initial_state, f)

    def load_state(self):
        with open(self.status_file, 'r') as f:
            return json.load(f)

    def save_state(self, state):
        with open(self.status_file, 'w') as f:
            json.dump(state, f, indent=4)

    def log_trade(self, action, asset, price, score, pnl=0, balance=0):
        new_row = {
            'Date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'Action': action,
            'Asset': asset,
            'Price': price,
            'Score': score,
            'PnL': pnl,
            'Balance': balance
        }
        df = pd.read_csv(self.history_file)
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(self.history_file, index=False)

    def execute_buy(self, asset, price, score):
        state = self.load_state()
        if asset in state['holdings']:
            return None 
            
        trade_size = 100 
        if state['balance'] < trade_size:
            return "Insufficient Balance"
            
        state['balance'] -= trade_size
        state['holdings'][asset] = {
            'entry_price': price,
            'quantity': trade_size / price,
            'entry_date': datetime.now().strftime("%Y-%m-%d")
        }
        
        self.save_state(state)
        self.log_trade("BUY", asset, price, score, 0, state['balance'])
        return f"✅ BUY EXECUTED: {asset} @ ${price}"

    def execute_sell(self, asset, price, score):
        state = self.load_state()
        if asset not in state['holdings']:
            return None 
            
        holding = state['holdings'][asset]
        quantity = holding['quantity']
        entry_price = holding['entry_price']
        
        revenue = quantity * price
        cost = quantity * entry_price
        profit = revenue - cost
        profit_pct = (profit / cost) * 100
        
        state['balance'] += revenue
        del state['holdings'][asset]
        
        self.save_state(state)
        self.log_trade("SELL", asset, price, score, profit, state['balance'])
        
        emoji = "💰" if profit > 0 else "🔻"
        return f"{emoji} SELL EXECUTED: {asset} | PnL: ${profit:.2f} ({profit_pct:.2f}%)"