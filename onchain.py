import requests
import datetime
import config

class BitqueryClient:
    def __init__(self):
        self.url = "https://graphql.bitquery.io"
        self.headers = {
            "X-API-KEY": config.BITQUERY_API_KEY,
            "Content-Type": "application/json"
        }

    def get_onchain_score(self, symbol):
        currency = symbol.split('/')[0]
        if currency != 'BTC': 
            return 50 
        
        query = """
        query ($network: BitcoinNetwork!, $token: String!, $since: ISO8601DateTime, $minVal: Float) {
          bitcoin(network: $network) {
            transfers(
              options: {desc: "amount", limit: 10}
              date: {since: $since}
              amount: {gt: $minVal}
            ) {
              amountUSD
              receiver { annotation }
            }
          }
        }
        """
        
        since_date = (datetime.datetime.now() - datetime.timedelta(days=1)).isoformat()
        params = {
            "network": "bitcoin",
            "token": currency,
            "since": since_date,
            "minVal": 10.0 
        }

        try:
            response = requests.post(
                self.url, 
                json={'query': query, 'variables': params}, 
                headers=self.headers
            )
            result = response.json()
            inflow_usd = 0
            
            if 'data' in result and 'bitcoin' in result['data']:
                transfers = result['data']['bitcoin']['transfers']
                for tx in transfers:
                    receiver = tx['receiver'].get('annotation', '')
                    if receiver and any(x in receiver.lower() for x in ['binance', 'coinbase', 'exchange']):
                        inflow_usd += tx.get('amountUSD', 0)
            
            if inflow_usd == 0: return 50
            risk_ratio = min(inflow_usd / 50000000, 1.0)
            return 50 - (risk_ratio * 50)
            
        except:
            return 50