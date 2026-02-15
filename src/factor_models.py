"""Factor Models - Calculate Momentum, Quality, Value, Low Volatility factors"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class FactorCalculator:
    """Calculate academic factor scores for stock selection."""
    
    def __init__(self, lookback_momentum: int = 252, skip_recent: int = 21):
        self.lookback_momentum = lookback_momentum
        self.skip_recent = skip_recent
    
    @staticmethod
    def zscore(series: pd.Series) -> pd.Series:
        """Calculate z-score normalization."""
        return (series - series.mean()) / series.std()
    
    def calculate_momentum(self, prices: pd.DataFrame) -> pd.Series:
        """
        Calculate Momentum factor (12-1 month returns).
        
        Args:
            prices: DataFrame of prices
            
        Returns:
            Series of momentum scores (z-score normalized)
        """
        # 12-month return
        ret_12m = prices.pct_change(self.lookback_momentum).iloc[-1]
        
        # 1-month return (to skip)
        ret_1m = prices.pct_change(self.skip_recent).iloc[-1]
        
        # Momentum = 12M return - 1M return (avoid reversal)
        momentum = ret_12m - ret_1m
        
        # Z-score normalization
        momentum_score = self.zscore(momentum.dropna())
        
        logger.info(f"Calculated momentum for {len(momentum_score)} stocks")
        return momentum_score
    
    def calculate_quality(self, fundamentals: pd.DataFrame) -> pd.Series:
        """
        Calculate Quality factor (profitability + safety).
        
        Args:
            fundamentals: DataFrame with ROE, ROA, profitMargin, debtToEquity
            
        Returns:
            Series of quality scores
        """
        # Z-scores for each component
        roe_score = self.zscore(fundamentals['roe'].dropna())
        roa_score = self.zscore(fundamentals['roa'].dropna())
        margin_score = self.zscore(fundamentals['profitMargin'].dropna())
        
        # Inverse debt (lower is better)
        debt_score = -self.zscore(fundamentals['debtToEquity'].dropna())
        
        # Combine with weights (0.3, 0.3, 0.2, 0.2)
        quality_score = (
            0.30 * roe_score +
            0.30 * roa_score +
            0.20 * margin_score +
            0.20 * debt_score
        )
        
        logger.info(f"Calculated quality for {len(quality_score)} stocks")
        return quality_score.dropna()
    
    def calculate_value(self, fundamentals: pd.DataFrame) -> pd.Series:
        """
        Calculate Value factor (inverse valuation multiples).
        
        Args:
            fundamentals: DataFrame with PE, PB, evToEbitda
            
        Returns:
            Series of value scores
        """
        # Inverse of valuation ratios (lower = better value)
        pe_score = -self.zscore(fundamentals['pe'].dropna())
        pb_score = -self.zscore(fundamentals['pb'].dropna())
        ev_ebitda_score = -self.zscore(fundamentals['evToEbitda'].dropna())
        
        # Combine with weights (0.4, 0.3, 0.3)
        value_score = (
            0.40 * pe_score +
            0.30 * pb_score +
            0.30 * ev_ebitda_score
        )
        
        logger.info(f"Calculated value for {len(value_score)} stocks")
        return value_score.dropna()
    
    def calculate_low_vol(self, prices: pd.DataFrame, lookback: int = 252) -> pd.Series:
        """
        Calculate Low Volatility factor (Betting Against Beta).
        
        Args:
            prices: DataFrame of prices
            lookback: Lookback period for volatility
            
        Returns:
            Series of low volatility scores
        """
        # Calculate returns
        returns = prices.pct_change()
        
        # Calculate realized volatility (annualized)
        volatility = returns.rolling(lookback).std() * np.sqrt(252)
        
        # Current volatility
        current_vol = volatility.iloc[-1]
        
        # Inverse z-score (lower vol = higher score)
        low_vol_score = -self.zscore(current_vol.dropna())
        
        logger.info(f"Calculated low vol for {len(low_vol_score)} stocks")
        return low_vol_score
    
    def calculate_all_factors(self, 
                            prices: pd.DataFrame, 
                            fundamentals: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all four factors.
        
        Args:
            prices: Price DataFrame
            fundamentals: Fundamentals DataFrame
            
        Returns:
            DataFrame with all factor scores
        """
        logger.info("Calculating all factors...")
        
        # Calculate each factor
        momentum = self.calculate_momentum(prices)
        quality = self.calculate_quality(fundamentals)
        value = self.calculate_value(fundamentals)
        low_vol = self.calculate_low_vol(prices)
        
        # Combine into single DataFrame
        factors = pd.DataFrame({
            'momentum': momentum,
            'quality': quality,
            'value': value,
            'low_vol': low_vol
        })
        
        # Drop rows with any missing factors
        factors = factors.dropna()
        
        logger.info(f"Computed factors for {len(factors)} stocks")
        return factors
    
    def composite_score(self, 
                       factors: pd.DataFrame, 
                       weights: Dict[str, float]) -> pd.Series:
        """
        Calculate composite factor score with custom weights.
        
        Args:
            factors: DataFrame with factor scores
            weights: Dict mapping factor name to weight
            
        Returns:
            Series of composite scores
        """
        composite = (
            weights['momentum'] * factors['momentum'] +
            weights['quality'] * factors['quality'] +
            weights['value'] * factors['value'] +
            weights['low_vol'] * factors['low_vol']
        )
        
        return composite


if __name__ == '__main__':
    # Test
    from data_pipeline import DataPipeline
    
    pipeline = DataPipeline()
    prices = pipeline.download_prices(start_date='2020-01-01')
    fundamentals = pipeline.download_all_fundamentals()
    
    calc = FactorCalculator()
    factors = calc.calculate_all_factors(prices, fundamentals)
    
    print("\nFactor scores:")
    print(factors.head())
    print(f"\nFactors calculated for {len(factors)} stocks")
    
    # Composite score with balanced weights
    weights = {'momentum': 0.30, 'quality': 0.30, 'value': 0.20, 'low_vol': 0.20}
    composite = calc.composite_score(factors, weights)
    print(f"\nTop 10 stocks by composite score:")
    print(composite.nlargest(10))
