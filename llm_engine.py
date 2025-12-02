import google.generativeai as genai
import config

class LLMAnalyst:
    def __init__(self):
        if not hasattr(config, 'GEMINI_API_KEY') or not config.GEMINI_API_KEY:
            self.model = None
            return
            
        try:
            genai.configure(api_key=config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        except:
            self.model = None

    def generate_analysis(self, coin, price, score, details, macro_score):
        if not self.model:
            return "AI Analysis not available."

        macro_text = "Risk ON (Dollar Weak)" if macro_score > 50 else "Risk OFF (Dollar Strong)"
        
        prompt = f"""
        Act as a Senior Crypto Hedge Fund Analyst.
        Write a very short, punchy analysis (max 3 sentences) for a Telegram alert based on this data:
        
        Asset: {coin}
        Current Price: {price}
        Total Algo Score: {score}/100
        
        Key Metrics:
        - Valuation Score: {details['Valuation']} (0=Expensive, 100=Cheap)
        - Trend Score: {details['Trend']} (0=Bearish, 100=Bullish)
        - Sentiment Score: {details['Sentiment']} (News & OnChain)
        - Global Macro: {macro_text}
        
        Constraint:
        - Be direct, professional, and hype-free.
        - Explain WHY the score is high/low based on the mix of metrics.
        - Do not use hashtags.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except:
            return "AI busy."