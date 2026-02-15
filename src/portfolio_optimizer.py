"""Portfolio Optimization - HRP with constraints"""

import pandas as pd
import numpy as np
from pypfopt import HRPOpt, expected_returns, risk_models
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class PortfolioOptimizer:
    """Hierarchical Risk Parity optimization with constraints."""
    
    def __init__(self,
                 min_weight: float = 0.02,
                 max_weight: float = 0.08,
                 max_sector_weight: float = 0.30):
        """
        Initialize optimizer.
        
        Args:
            min_weight: Minimum position size
            max_weight: Maximum position size
            max_sector_weight: Maximum sector allocation
        """
        self.min_weight = min_weight
        self.max_weight = max_weight
        self.max_sector_weight = max_sector_weight
    
    def optimize_hrp(self, 
                    prices: pd.DataFrame,
                    selected_tickers: List[str]) -> Dict[str, float]:
        """
        Optimize portfolio using Hierarchical Risk Parity.
        
        Args:
            prices: Historical price data
            selected_tickers: List of selected stocks
            
        Returns:
            Dictionary of ticker: weight
        """
        # Filter prices for selected tickers
        prices_selected = prices[selected_tickers].dropna()
        
        if len(prices_selected.columns) < 2:
            logger.error("Need at least 2 stocks for optimization")
            return {}
        
        # Calculate returns
        returns = prices_selected.pct_change().dropna()
        
        try:
            # HRP optimization
            hrp = HRPOpt(returns)
            weights = hrp.optimize()
            
            # Apply min/max constraints
            weights_dict = {}
            for ticker, weight in weights.items():
                constrained_weight = np.clip(weight, self.min_weight, self.max_weight)
                weights_dict[ticker] = constrained_weight
            
            # Renormalize to sum to 1
            total = sum(weights_dict.values())
            weights_dict = {k: v/total for k, v in weights_dict.items()}
            
            logger.info(f"Optimized portfolio with {len(weights_dict)} positions")
            return weights_dict
            
        except Exception as e:
            logger.error(f"Optimization failed: {e}")
            # Fallback to equal weights
            n = len(selected_tickers)
            equal_weights = {ticker: 1.0/n for ticker in selected_tickers}
            logger.info(f"Using equal weights for {n} positions")
            return equal_weights
    
    def apply_sector_constraints(self,
                                weights: Dict[str, float],
                                sectors: pd.Series) -> Dict[str, float]:
        """
        Apply sector concentration constraints.
        
        Args:
            weights: Current portfolio weights
            sectors: Sector mapping for each ticker
            
        Returns:
            Adjusted weights
        """
        # Calculate sector allocations
        sector_alloc = {}
        for ticker, weight in weights.items():
            if ticker in sectors.index:
                sector = sectors[ticker]
                sector_alloc[sector] = sector_alloc.get(sector, 0) + weight
        
        # Check for violations
        violations = {s: w for s, w in sector_alloc.items() if w > self.max_sector_weight}
        
        if violations:
            logger.warning(f"Sector constraint violations: {violations}")
            # Simple fix: scale down overweight sectors
            adjusted_weights = weights.copy()
            for sector, excess_weight in violations.items():
                scale_factor = self.max_sector_weight / excess_weight
                for ticker, weight in weights.items():
                    if ticker in sectors.index and sectors[ticker] == sector:
                        adjusted_weights[ticker] = weight * scale_factor
            
            # Renormalize
            total = sum(adjusted_weights.values())
            adjusted_weights = {k: v/total for k, v in adjusted_weights.items()}
            return adjusted_weights
        
        return weights
    
    def optimize_with_constraints(self,
                                  prices: pd.DataFrame,
                                  selected_tickers: List[str],
                                  sectors: pd.Series) -> Dict[str, float]:
        """
        Full optimization with all constraints.
        
        Args:
            prices: Price data
            selected_tickers: Selected stocks
            sectors: Sector mapping
            
        Returns:
            Final optimized weights
        """
        # Initial HRP optimization
        weights = self.optimize_hrp(prices, selected_tickers)
        
        # Apply sector constraints
        weights = self.apply_sector_constraints(weights, sectors)
        
        return weights


if __name__ == '__main__':
    from data_pipeline import DataPipeline
    
    pipeline = DataPipeline()
    prices = pipeline.download_prices(start_date='2020-01-01')
    fundamentals = pipeline.download_all_fundamentals()
    
    # Select top 25 stocks by market cap (simple example)
    top_tickers = fundamentals.nlargest(25, 'marketCap').index.tolist()
    top_tickers = [t for t in top_tickers if t in prices.columns]
    
    optimizer = PortfolioOptimizer()
    weights = optimizer.optimize_hrp(prices, top_tickers[:20])
    
    print("\nOptimized Portfolio Weights:")
    for ticker, weight in sorted(weights.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"{ticker}: {weight:.2%}")
    
    print(f"\nTotal positions: {len(weights)}")
    print(f"Min weight: {min(weights.values()):.2%}")
    print(f"Max weight: {max(weights.values()):.2%}")
