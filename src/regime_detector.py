"""Regime Detection - Detect market regime (bull/bear/balanced) based on VIX"""

import pandas as pd
import numpy as np
from typing import Literal
import logging

logger = logging.getLogger(__name__)

RegimeType = Literal['bull', 'balanced', 'bear']


class RegimeDetector:
    """Detect market regime for adaptive factor weighting."""
    
    def __init__(self, 
                 bull_threshold: float = 15.0,
                 bear_threshold: float = 25.0):
        """
        Initialize regime detector.
        
        Args:
            bull_threshold: VIX level below which = bull market
            bear_threshold: VIX level above which = bear market
        """
        self.bull_threshold = bull_threshold
        self.bear_threshold = bear_threshold
    
    def detect_regime(self, vix: float) -> RegimeType:
        """
        Detect current market regime based on VIX level.
        
        Args:
            vix: Current VIX value
            
        Returns:
            'bull', 'balanced', or 'bear'
        """
        if vix < self.bull_threshold:
            regime = 'bull'
        elif vix > self.bear_threshold:
            regime = 'bear'
        else:
            regime = 'balanced'
        
        logger.info(f"VIX = {vix:.2f} -> Regime = {regime}")
        return regime
    
    def get_factor_weights(self, regime: RegimeType) -> dict:
        """
        Get factor weights for current regime.
        
        Args:
            regime: Current market regime
            
        Returns:
            Dictionary of factor weights
        """
        weights = {
            'bull': {
                'momentum': 0.40,
                'quality': 0.30,
                'value': 0.15,
                'low_vol': 0.15
            },
            'balanced': {
                'momentum': 0.30,
                'quality': 0.30,
                'value': 0.20,
                'low_vol': 0.20
            },
            'bear': {
                'momentum': 0.10,
                'quality': 0.35,
                'value': 0.15,
                'low_vol': 0.40
            }
        }
        
        return weights[regime]
    
    def detect_regime_series(self, vix_series: pd.Series) -> pd.Series:
        """
        Detect regime for time series of VIX values.
        
        Args:
            vix_series: Series of VIX values
            
        Returns:
            Series of regime labels
        """
        regimes = vix_series.apply(self.detect_regime)
        
        # Calculate regime distribution
        regime_dist = regimes.value_counts(normalize=True) * 100
        logger.info(f"Regime distribution:\n{regime_dist}")
        
        return regimes


if __name__ == '__main__':
    from data_pipeline import DataPipeline
    
    pipeline = DataPipeline()
    vix = pipeline.get_vix(start_date='2020-01-01')
    
    detector = RegimeDetector()
    
    # Current regime
    current_regime = detector.detect_regime(vix.iloc[-1])
    print(f"\nCurrent VIX: {vix.iloc[-1]:.2f}")
    print(f"Current regime: {current_regime}")
    
    # Get weights for current regime
    weights = detector.get_factor_weights(current_regime)
    print(f"\nFactor weights for {current_regime} market:")
    for factor, weight in weights.items():
        print(f"  {factor}: {weight:.1%}")
    
    # Historical regime distribution
    regimes = detector.detect_regime_series(vix)
    print(f"\nRegime distribution 2020-2024:")
    print(regimes.value_counts(normalize=True) * 100)
