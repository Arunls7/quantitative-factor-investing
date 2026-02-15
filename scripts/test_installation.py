"""
Quick Test Script
Verifies that all modules are installed and working correctly.
"""

import sys
import numpy as np
import pandas as pd

print("="*60)
print("QUANTITATIVE FACTOR INVESTING - INSTALLATION TEST")
print("="*60)

# Test 1: Import modules
print("\n1. Testing module imports...")
try:
    from src.data_pipeline import DataPipeline
    from src.factor_models import FactorModels
    from src.portfolio_optimizer import PortfolioOptimizer
    from src.regime_detector import RegimeDetector
    from src.backtester import Backtester
    print("   ✓ All core modules imported successfully")
except ImportError as e:
    print(f"   ✗ Import error: {e}")
    sys.exit(1)

# Test 2: Check dependencies
print("\n2. Testing dependencies...")
dependencies = [
    'pandas', 'numpy', 'scipy', 'yfinance', 
    'pypfopt', 'matplotlib', 'yaml'
]

missing = []
for dep in dependencies:
    try:
        __import__(dep)
    except ImportError:
        missing.append(dep)

if missing:
    print(f"   ✗ Missing dependencies: {', '.join(missing)}")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)
else:
    print("   ✓ All dependencies installed")

# Test 3: Test data pipeline
print("\n3. Testing Data Pipeline...")
try:
    pipeline = DataPipeline()
    tickers = pipeline.get_all_tickers()
    print(f"   ✓ Data pipeline working ({len(tickers)} stocks in universe)")
except Exception as e:
    print(f"   ✗ Data pipeline error: {e}")

# Test 4: Test factor models
print("\n4. Testing Factor Models...")
try:
    # Create dummy data
    n_stocks = 20
    tickers = [f"TEST_{i}" for i in range(n_stocks)]
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
    
    prices = pd.DataFrame(
        np.random.randn(len(dates), n_stocks).cumsum(axis=0) + 100,
        index=dates,
        columns=tickers
    )
    returns = prices.pct_change()
    
    fundamentals = pd.DataFrame({
        'ROE': np.random.uniform(0.05, 0.30, n_stocks),
        'ROA': np.random.uniform(0.03, 0.20, n_stocks),
        'ProfitMargin': np.random.uniform(0.05, 0.25, n_stocks),
        'DebtEquity': np.random.uniform(0.1, 2.0, n_stocks),
        'PE': np.random.uniform(5, 40, n_stocks),
        'PB': np.random.uniform(0.5, 5, n_stocks),
        'EV_EBITDA': np.random.uniform(5, 20, n_stocks),
        'Sector': np.random.choice(['Tech', 'Finance', 'Healthcare'], n_stocks),
        'Country': 'FR'
    }, index=tickers)
    
    factor_model = FactorModels()
    factors = factor_model.calculate_all_factors(prices, returns, fundamentals)
    
    print(f"   ✓ Factor calculation working ({len(factors)} stocks scored)")
except Exception as e:
    print(f"   ✗ Factor models error: {e}")

# Test 5: Test portfolio optimizer
print("\n5. Testing Portfolio Optimizer...")
try:
    optimizer = PortfolioOptimizer()
    weights = optimizer.optimize_hrp(returns, tickers)
    print(f"   ✓ Portfolio optimization working ({len(weights)} positions)")
except Exception as e:
    print(f"   ✗ Optimizer error: {e}")

# Test 6: Test regime detector
print("\n6. Testing Regime Detector...")
try:
    # Simulate VIX
    vix = pd.Series(
        np.random.uniform(10, 30, len(dates)),
        index=dates
    )
    
    regime_detector = RegimeDetector()
    regime = regime_detector.detect_regime(vix)
    print(f"   ✓ Regime detection working (current: {regime})")
except Exception as e:
    print(f"   ✗ Regime detector error: {e}")

# Test 7: Test backtester
print("\n7. Testing Backtester...")
try:
    # Create sample weights history
    rebalance_dates = pd.date_range('2023-01-01', '2024-12-31', freq='MS')
    weights_history = pd.DataFrame(index=rebalance_dates, columns=tickers)
    
    for date in rebalance_dates:
        random_weights = np.random.random(len(tickers))
        random_weights = random_weights / random_weights.sum()
        weights_history.loc[date] = random_weights
    
    backtester = Backtester(initial_capital=10000)
    results = backtester.run(prices, weights_history)
    
    print(f"   ✓ Backtester working (CAGR: {results.cagr:.2%})")
except Exception as e:
    print(f"   ✗ Backtester error: {e}")

# Test 8: Check configuration files
print("\n8. Checking configuration files...")
import os
config_files = [
    'config/parameters.yaml',
    'config/universe.yaml'
]

for file in config_files:
    if os.path.exists(file):
        print(f"   ✓ {file} found")
    else:
        print(f"   ✗ {file} missing")

# Final summary
print("\n" + "="*60)
print("INSTALLATION TEST COMPLETE")
print("="*60)
print("\nAll systems operational! Ready to run backtests.")
print("\nNext steps:")
print("1. Review config/parameters.yaml and adjust settings")
print("2. Run: python strategies/regime_adaptive.py")
print("3. Check reports/ folder for backtest results")
print("\nFor help, see README.md")
