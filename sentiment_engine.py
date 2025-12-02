from transformers import BertTokenizer, BertForSequenceClassification, pipeline
import numpy as np

class FinBERTEngine:
    def __init__(self):
        self.tokenizer = BertTokenizer.from_pretrained('yiyanghkust/finbert-tone')
        self.model = BertForSequenceClassification.from_pretrained('yiyanghkust/finbert-tone')
        self.nlp = pipeline("sentiment-analysis", model=self.model, tokenizer=self.tokenizer)
        
    def calculate_aggregate_sentiment(self, articles_list):
        if not articles_list:
            return 50
        
        scores = []
        for article in articles_list:
            text = article['text'][:1500] 
            try:
                result = self.nlp(text)[0]
                val = 0
                if result['label'] == 'Positive': val = result['score']
                elif result['label'] == 'Negative': val = -result['score']
                scores.append(val)
            except:
                continue
                
        if not scores: return 50
        final_avg = np.mean(scores)
        scaled_score = (final_avg + 1) * 50
        return max(0, min(100, scaled_score))