import requests
from newspaper import Article
import config

class NewsScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/91.0.4472.124 Safari/537.36'
        }

    def fetch_crypto_panic_links(self, symbol):
        ticker = symbol.split('/')[0]
        url = f"https://cryptopanic.com/api/v1/posts/?auth_token={config.CRYPTO_PANIC_API_KEY}&currencies={ticker}&kind=news"
        
        try:
            response = requests.get(url, headers=self.headers)
            data = response.json()
            
            links = []
            if 'results' in data:
                for post in data['results'][:config.NEWS_LIMIT_PER_COIN]:
                    if 'domain' in post:
                        links.append(post['url'])
            return links
        except:
            return []

    def get_articles(self, symbol):
        links = self.fetch_crypto_panic_links(symbol)
        articles_data = []
        for link in links:
            try:
                article = Article(link)
                article.download()
                article.parse()
                if len(article.text) > 200:
                    articles_data.append({'text': article.text})
            except:
                continue
        return articles_data