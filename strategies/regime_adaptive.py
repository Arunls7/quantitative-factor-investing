"""Regime-Adaptive Multi-Factor Strategy"""

import sys
sys.path.append('../src')

from data_pipeline import DataPipeline
from factor_models import FactorCalculator
from regime_detector import RegimeDetector
from portfolio_optimizer import PortfolioOptimizer

import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RegimeAdaptiveStrategy:
    """Multi-factor strategy with regime-based adaptive weighting."""
    
    def __init__(self, 
                 n_positions: int = 25,
                 min_market_cap: float = 1e9):
        """
        Initialize strategy.
        
        Args:
            n_positions: Number of positions to hold
            min_market_cap: Minimum market cap filter (USD/EUR)
        """
        self.n_positions = n_positions
        self.min_market_cap = min_market_cap
        
        # Initialize components
        self.pipeline = DataPipeline()
        self.factor_calc = FactorCalculator()
        self.regime_detector = RegimeDetector()
        self.optimizer = PortfolioOptimizer()
    
    def generate_signals(self, as_of_date: str = None) -> pd.DataFrame:
        """
        Generate portfolio signals for a specific date.
        
        Args:
            as_of_date: Date to generate signals (defaults to latest)
            
        Returns:
            DataFrame with tickers and recommended weights
        """
        logger.info(f"Generating signals as of {as_of_date or 'latest'}")
        
        # 1. Download data
        prices = self.pipeline.download_prices(start_date='2020-01-01', end_date=as_of_date)
        fundamentals = self.pipeline.download_all_fundamentals()
        vix = self.pipeline.get_vix()
        
        # 2. Filter universe by market cap
        fundamentals_filtered = fundamentals[fundamentals['marketCap'] >= self.min_market_cap]
        common_tickers = list(set(prices.columns) & set(fundamentals_filtered.index))
        
        prices = prices[common_tickers]
        fundamentals = fundamentals_filtered.loc[common_tickers]
        
        logger.info(f"Universe after filters: {len(common_tickers)} stocks")
        
        # 3. Calculate factors
        factors = self.factor_calc.calculate_all_factors(prices, fundamentals)
        
        # 4. Detect regime
        current_vix = vix.iloc[-1] if as_of_date is None else vix.loc[:as_of_date].iloc[-1]
        regime = self.regime_detector.detect_regime(current_vix)
        factor_weights = self.regime_detector.get_factor_weights(regime)
        
        logger.info(f"Current regime: {regime.upper()}")
        logger.info(f"Factor weights: {factor_weights}")
        
        # 5. Calculate composite score
        composite_score = self.factor_calc.composite_score(factors, factor_weights)
        
        # 6. Select top N stocks
        top_stocks = composite_score.nlargest(self.n_positions).index.tolist()
        
        logger.info(f"Selected {len(top_stocks)} stocks for portfolio")
        
        # 7. Optimize weights using HRP
        weights = self.optimizer.optimize_with_constraints(
            prices, 
            top_stocks,
            fundamentals['sector']
        )
        
        # 8. Create output DataFrame
        signals = pd.DataFrame({
            'ticker': list(weights.keys()),
            'weight': list(weights.values()),
            'composite_score': [composite_score[t] for t in weights.keys()],
            'momentum': [factors.loc[t, 'momentum'] for t in weights.keys()],
            'quality': [factors.loc[t, 'quality'] for t in weights.keys()],
            'value': [factors.loc[t, 'value'] for t in weights.keys()],
            'low_vol': [factors.loc[t, 'low_vol'] for t in weights.keys()],
        })
        
        # Add sector info
        signals['sector'] = signals['ticker'].map(fundamentals['sector'])
        
        # Sort by weight
        signals = signals.sort_values('weight', ascending=False)
        
        return signals
    
    def get_portfolio_summary(self, signals: pd.DataFrame) -> dict:
        """Get portfolio summary statistics."""
        summary = {
            'n_positions': len(signals),
            'regime': 'See signals generation',
            'top_sector': signals.groupby('sector')['weight'].sum().idxmax(),
            'sector_concentration': signals.groupby('sector')['weight'].sum().max(),
            'avg_weight': signals['weight'].mean(),
            'max_weight': signals['weight'].max(),
            'min_weight': signals['weight'].min(),
        }
        return summary


if __name__ == '__main__':
    # Run strategy
    strategy = RegimeAdaptiveStrategy(n_positions=25)
    
    # Generate current signals
    signals = strategy.generate_signals()
    
    print("\n" + "="*80)
    print("PORTFOLIO RECOMMENDATIONS")
    print("="*80)
    
    print(f"\nTop 10 Positions:")
    print(signals[['ticker', 'weight', 'sector', 'composite_score']].head(10).to_string(index=False))
    
    print(f"\nSector Allocation:")
    sector_alloc = signals.groupby('sector')['weight'].sum().sort_values(ascending=False)
    for sector, weight in sector_alloc.items():
        print(f"  {sector}: {weight:.1%}")
    
    summary = strategy.get_portfolio_summary(signals)
    print(f"\nPortfolio Summary:")
    for key, value in summary.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.2%}")
        else:
            print(f"  {key}: {value}")
    
    print("\n" + "="*80)
