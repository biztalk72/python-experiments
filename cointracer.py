
import datetime

import ccxt
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

# Binance 거래소 설정
exchange = ccxt.binance()34명

# 1년 전 날짜 계산
start_date = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime('%Y-%m-%d')
since = exchange.parse8601(start_date)

# 데이터 수집 함수
def fetch_crypto_data(symbol):
    ohlcv = exchange.fetch_ohlcv(symbol, '1d', since)
    df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    df.set_index('timestamp', inplace=True)
    return df['close']

# 비트코인, 이더리움, 도지코인 데이터 수집
btc_data = fetch_crypto_data('BTC/USDT')
eth_data = fetch_crypto_data('ETH/USDT')
doge_data = fetch_crypto_data('DOGE/USDT')

# 데이터 출력
print("비트코인 종가 데이터:")
print(btc_data)
print("\n이더리움 종가 데이터:")
print(eth_data)
print("\n도지코인 종가 데이터:")
print(doge_data)

# 데이터프레임 생성
df = pd.DataFrame({
    'BTC': btc_data,
    'ETH': eth_data,
    'DOGE': doge_data
})

# 결측값 제거
df.dropna(inplace=True)

# 상관계수 계산
correlation_matrix = df.corr()

print("\n상관계수:")
print(correlation_matrix)
