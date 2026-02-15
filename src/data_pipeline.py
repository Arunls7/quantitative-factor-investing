"""Data Pipeline - Download and preprocess market data"""

import yfinance as yf
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPipeline:
    """Handles data download and preprocessing."""
    
    def __init__(self, universe_path: str = 'config/universe.yaml'):
        self.universe_path = universe_path
        self.tickers = self._load_universe()
        self.cache_dir = Path('data/raw')
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def _load_universe(self) -> Dict[str, List[str]]:
        """Load stock universe from YAML."""
        with open(self.universe_path, 'r') as f:
            universe = yaml.safe_load(f)
        
        tickers = {'europe': [], 'us': []}
        
        for region, countries in universe.items():
            if region == 'europe':
                for country, stocks in countries.items():
                    tickers['europe'].extend(stocks)
            elif region == 'us':
                for sector, stocks in countries.items():
                    tickers['us'].extend(stocks)
        
        logger.info(f"Loaded {len(tickers['europe'])} EU + {len(tickers['us'])} US tickers")
        return tickers
    
    def get_all_tickers(self) -> List[str]:
        """Get all tickers."""
        return self.tickers['europe'] + self.tickers['us']
    
    def download_prices(self, start_date: str = '2015-01-01', 
                       end_date: Optional[str] = None) -> pd.DataFrame:
        """Download price data."""
        logger.info(f"Downloading prices for {len(self.get_all_tickers())} tickers")
        
        data = yf.download(
            self.get_all_tickers(),
            start=start_date,
            end=end_date,
            progress=True
        )
        
        prices = data['Adj Close'] if 'Adj Close' in data.columns.levels[0] else data['Close']
        
        # Remove tickers with >50% missing data
        missing_pct = prices.isnull().sum() / len(prices)
        valid_tickers = missing_pct[missing_pct < 0.5].index.tolist()
        prices = prices[valid_tickers].fillna(method='ffill', limit=5)
        
        logger.info(f"Downloaded {len(valid_tickers)} valid tickers")
        return prices
    
    def get_vix(self, start_date: str = '2015-01-01') -> pd.Series:
        """Download VIX data."""
        vix = yf.download('^VIX', start=start_date, progress=False)
        return vix['Close']
    
    def get_fundamentals(self, ticker: str) -> Dict:
        """Get fundamental data for single ticker."""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            return {
                'ticker': ticker,
                'marketCap': info.get('marketCap', np.nan),
                'pe': info.get('trailingPE', np.nan),
                'pb': info.get('priceToBook', np.nan),
                'roe': info.get('returnOnEquity', np.nan) * 100 if info.get('returnOnEquity') else np.nan,
                'roa': info.get('returnOnAssets', np.nan) * 100 if info.get('returnOnAssets') else np.nan,
                'profitMargin': info.get('profitMargins', np.nan) * 100 if info.get('profitMargins') else np.nan,
                'debtToEquity': info.get('debtToEquity', np.nan),
                'evToEbitda': info.get('enterpriseToEbitda', np.nan),
                'sector': info.get('sector', 'Unknown'),
            }
        except Exception as e:
            logger.warning(f"Error for {ticker}: {e}")
            return {'ticker': ticker}
    
    def download_all_fundamentals(self) -> pd.DataFrame:
        """Download fundamentals for all tickers."""
        logger.info("Downloading fundamentals...")
        fundamentals = [self.get_fundamentals(t) for t in self.get_all_tickers()]
        df = pd.DataFrame(fundamentals).set_index('ticker')
        logger.info(f"Downloaded {len(df)} fundamentals")
        return df


if __name__ == '__main__':
    pipeline = DataPipeline()
    prices = pipeline.download_prices(start_date='2020-01-01')
    print(f"Prices shape: {prices.shape}")
    vix = pipeline.get_vix()
    print(f"VIX current: {vix.iloc[-1]:.2f}")
