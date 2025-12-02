import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import config
from data_loader import MarketDataLoader
from backtest import Backtester
import os
import json

st.set_page_config(
    page_title="Indodax 3D Advisor + Portfolio",
    layout="wide",
)

st.markdown("""
<style>
    .metric-card { background-color: #0e1117; border: 1px solid #30333d; padding: 10px; border-radius: 5px; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_loader():
    return MarketDataLoader()

@st.cache_resource
def get_backtester():
    return Backtester(initial_capital=1000)

@st.cache_data(ttl=3600)
def load_all_data(_loader):
    macro = _loader.fetch_macro_data()
    crypto_results = {}
    
    progress_text = "Starting AI Analysis..."
    my_bar = st.progress(0, text=progress_text)
    
    total = len(config.TARGET_COINS)
    for i, coin in enumerate(config.TARGET_COINS):
        my_bar.progress((i)/total, text=f"Analyzing {coin}...")
        data = _loader.fetch_crypto_data(coin)
        if data:
            crypto_results[coin] = data
            
    my_bar.progress(1.0, text="Analysis Complete!")
    my_bar.empty()
    return macro, crypto_results

def calculate_final_score(data_pack, macro_score):
    val_score = data_pack['valuation_score']
    df = data_pack['dataframe']
    last_row = df.iloc[-1]
    
    trend_score = 0
    if last_row['close'] > last_row['EMA_55']: trend_score += 60 
    if last_row['close'] > last_row['EMA_21']: trend_score += 20 
    if 40 <= last_row['RSI'] <= 70: trend_score += 20 
    trend_score = min(100, trend_score)
        
    sentiment = (data_pack['sentiment_score'] * 0.7) + (data_pack['onchain_score'] * 0.3)
    
    final_score = (
        (val_score * config.WEIGHT_VALUE / 100) +
        (macro_score * config.WEIGHT_MACRO / 100) +
        (trend_score * config.WEIGHT_TREND / 100) +
        (sentiment * config.WEIGHT_SENTIMENT / 100)
    )
    
    details = {
        'Valuation': val_score, 
        'Trend': trend_score, 
        'Sentiment': sentiment,
        'Price': last_row['close']
    }
    return final_score, details

def main():
    st.title("🛡️ Crypto Macro-Swing Advisor")
    st.markdown(f"**Strategy:** Hybrid Buffett-Simons | **Timeframe:** 3-Day (USD Converted)")
    
    tab1, tab2, tab3 = st.tabs(["📊 Live Dashboard", "⏳ Backtest Validator", "💼 Live Portfolio"])
    
    loader = get_loader()
    backtester = get_backtester()
    macro_data, crypto_data = load_all_data(loader)
    
    macro_score = 50
    dxy_trend = "Neutral"
    if 'DXY' in macro_data:
        dxy = macro_data['DXY'].iloc[-1]
        if dxy['close'] < dxy['EMA_50']:
            macro_score = 80
            dxy_trend = "Risk ON (Bullish)"
            if dxy['Slope'] < 0: macro_score = 100
        else:
            macro_score = 20
            dxy_trend = "Risk OFF (Bearish)"
            if dxy['Slope'] > 0: macro_score = 0

    with tab1:
        if st.button("Refresh Data", key="refresh_btn"):
            st.cache_data.clear()

        st.sidebar.header("Global Economy")
        st.sidebar.metric("Macro Climate (DXY)", dxy_trend, f"Score: {macro_score}")

        st.subheader("Asset Leaderboard")
        
        if not crypto_data:
            st.warning("Data belum tersedia.")
        else:
            ranking = []
            for coin, data in crypto_data.items():
                score, dets = calculate_final_score(data, macro_score)
                status = "HOLD"
                if score >= 80: status = "STRONG BUY"
                elif score >= 60: status = "ACCUMULATE"
                elif score <= 30: status = "SELL/AVOID"
                
                price_val = dets['Price']
                price_str = f"${price_val:,.8f}" if price_val < 0.01 else f"${price_val:,.2f}"
                
                ranking.append({
                    "Asset": coin, "Total Score": round(score, 1), "Action": status,
                    "Price (USD)": price_str, "Valuation": round(dets['Valuation'], 1),
                    "Trend": round(dets['Trend'], 1), "Sentiment": round(dets['Sentiment'], 1)
                })
                
            df_rank = pd.DataFrame(ranking).sort_values(by="Total Score", ascending=False)
            st.dataframe(df_rank, use_container_width=True)

            st.write("---")
            selected = st.selectbox("Select Asset Chart:", [r['Asset'] for r in ranking])
            if selected:
                df = crypto_data[selected]['dataframe']
                fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_width=[0.2, 0.7])
                fig.add_trace(go.Candlestick(x=df.index, open=df['open'], high=df['high'], low=df['low'], close=df['close'], name='Price'), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['EMA_21'], line=dict(color='yellow'), name='EMA 21'), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['EMA_55'], line=dict(color='cyan'), name='EMA 55'), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], line=dict(color='#a32eff'), name='RSI'), row=2, col=1)
                fig.add_hline(y=70, row=2, col=1, line_dash="dot"); fig.add_hline(y=40, row=2, col=1, line_dash="dot")
                fig.update_layout(height=600, template="plotly_dark", title=f"{selected} Live Chart")
                st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.header("⏳ Strategy Validator")
        st.markdown("**Prove it works!** Simulasi data historis (Modal: $1,000).")
        
        if not crypto_data:
            st.error("Data belum tersedia.")
        else:
            available_coins = list(crypto_data.keys())
            target_backtest = st.selectbox("Pilih Aset untuk Backtest:", available_coins)
            
            if st.button(f"Run Backtest for {target_backtest}"):
                if target_backtest in crypto_data:
                    with st.spinner("Travelling back in time..."):
                        coin_data = crypto_data[target_backtest]['dataframe']
                        results = backtester.run_backtest(coin_data, macro_data)
                        
                        res_df = results['dataframe']
                        final_bal = results['final_balance']
                        roi = results['total_return']
                        bh_roi = results['buy_hold_return']
                        
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Final Balance", f"${final_bal:,.2f}", f"{roi:.2f}% ROI")
                        col2.metric("Buy & Hold Return", f"{bh_roi:.2f}%", "Market Benchmark")
                        
                        status = "OUTPERFORMED MARKET 🚀" if roi > bh_roi else "UNDERPERFORMED 🐢"
                        col3.info(f"Verdict: Strategy {status}")
                        
                        fig_bt = go.Figure()
                        fig_bt.add_trace(go.Scatter(x=res_df.index, y=res_df['Equity'], mode='lines', name='Bot Strategy ($)', line=dict(color='#00CC96', width=3)))
                        normalized_price = (res_df['close'] / res_df['close'].iloc[0]) * 1000
                        fig_bt.add_trace(go.Scatter(x=res_df.index, y=normalized_price, mode='lines', name='Buy & Hold ($)', line=dict(color='gray', dash='dot')))
                        fig_bt.update_layout(title="Growth of $1,000 Investment", template="plotly_dark")
                        st.plotly_chart(fig_bt, use_container_width=True)

    with tab3:
        st.header("💼 Live Paper Trading Portfolio")
        st.markdown("Rekam jejak transaksi otomatis (Forward Testing).")
        
        if os.path.exists('portfolio_status.json'):
            with open('portfolio_status.json', 'r') as f:
                status = json.load(f)
            col1, col2 = st.columns(2)
            col1.metric("Available Cash", f"${status['balance']:,.2f}")
            col2.metric("Active Holdings", len(status['holdings']))
            if status['holdings']:
                st.subheader("Current Holdings")
                st.json(status['holdings'])
        
        st.write("---")
        
        if os.path.exists('trade_history.csv'):
            st.subheader("Transaction History")
            try:
                df_hist = pd.read_csv('trade_history.csv')
                def color_pnl(val):
                    if pd.isna(val) or val == 0: return 'color: white'
                    return f'color: {"green" if val > 0 else "red"}'

                if not df_hist.empty:
                    st.dataframe(df_hist.style.applymap(color_pnl, subset=['PnL']), use_container_width=True)
                    fig_perf = go.Figure()
                    fig_perf.add_trace(go.Scatter(x=df_hist['Date'], y=df_hist['Balance'], mode='lines+markers', name='Portfolio Balance', line=dict(color='#00CC96')))
                    fig_perf.update_layout(title="Portfolio Growth Over Time", template="plotly_dark")
                    st.plotly_chart(fig_perf, use_container_width=True)
                else:
                    st.info("Belum ada transaksi. Bot sedang menunggu sinyal Buy.")
            except:
                st.error("Error reading history")

if __name__ == "__main__":
    main()