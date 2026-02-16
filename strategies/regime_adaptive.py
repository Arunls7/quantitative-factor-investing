"""Quantitative Portfolio Strategy"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

TICKERS = ['AAPL', 'MSFT', 'GOOGL', 'NVDA', 'META', 'AMZN', 'TSLA',
           'JPM', 'V', 'MA', 'JNJ', 'UNH', 'WMT', 'HD', 'PG']

def test_connection():
    """Test si yfinance marche"""
    try:
        test = yf.download('AAPL', start='2024-01-01', end='2024-01-10', progress=False)
        return len(test) > 0
    except:
        return False

def generate_demo_portfolio():
    """Portfolio de démonstration"""
    print("⚠️  Using DEMO data (yfinance unavailable)")
    
    demo_data = {
        'Ticker': ['NVDA', 'MSFT', 'AAPL', 'META', 'GOOGL', 'AMZN', 
                   'V', 'MA', 'UNH', 'JPM', 'HD', 'WMT', 'PG', 'JNJ', 'TSLA'],
        'Weight': ['6.7%'] * 15,
        'Momentum': [2.45, 2.12, 1.89, 1.67, 1.45, 1.23, 1.01, 0.89, 
                     0.67, 0.45, 0.23, 0.12, -0.01, -0.23, -0.45]
    }
    
    return pd.DataFrame(demo_data), "BALANCED", 18.5

def generate_portfolio(n_positions=15):
    """Generate real portfolio"""
    
    # Test connection
    if not test_connection():
        return generate_demo_portfolio()
    
    print("Downloading live data...")
    
    prices_dict = {}
    for ticker in TICKERS:
        try:
            print(f"  {ticker}...", end=' ')
            df = yf.Ticker(ticker).history(period='3y')
            if len(df) > 500:
                prices_dict[ticker] = df['Close']
                print("✓")
            else:
                print("✗ (insufficient data)")
        except Exception as e:
            print(f"✗ ({str(e)[:30]})")
    
    if len(prices_dict) == 0:
        print("\n⚠️  No data downloaded, using DEMO")
        return generate_demo_portfolio()
    
    prices = pd.DataFrame(prices_dict)
    print(f"\n✓ Downloaded {len(prices.columns)} tickers")
    
    # Momentum
    if len(prices) < 252:
        print("⚠️  Not enough historical data, using DEMO")
        return generate_demo_portfolio()
    
    ret_12m = prices.pct_change(252).iloc[-1]
    ret_1m = prices.pct_change(21).iloc[-1]
    momentum = ret_12m - ret_1m
    momentum_z = (momentum - momentum.mean()) / momentum.std()
    momentum_z = momentum_z.dropna()
    
    # VIX
    try:
        vix_ticker = yf.Ticker('^VIX')
        vix_data = vix_ticker.history(period='1mo')
        vix_value = float(vix_data['Close'].iloc[-1])
        
        if vix_value < 15:
            regime = "BULL"
        elif vix_value > 25:
            regime = "BEAR"
        else:
            regime = "BALANCED"
    except:
        vix_value = 18.0
        regime = "BALANCED"
    
    # Top N
    n = min(n_positions, len(momentum_z))
    top = momentum_z.nlargest(n)
    
    results = pd.DataFrame({
        'Ticker': top.index,
        'Weight': [f"{100/n:.1f}%" for _ in range(n)],
        'Momentum': [f"{v:.2f}" for v in top.values]
    })
    
    return results, regime, vix_value

if __name__ == '__main__':
    print("\n" + "="*70)
    print("QUANTITATIVE PORTFOLIO STRATEGY - US EQUITIES")
    print("="*70 + "\n")
    
    try:
        portfolio, regime, vix = generate_portfolio(n_positions=15)
        
        print("\nTOP 15 POSITIONS:\n")
        print(portfolio.to_string(index=False))
        
        print(f"\n{'─'*70}")
        print(f"Total positions: {len(portfolio)}")
        print(f"Market regime: {regime} (VIX: {vix:.1f})")
        print(f"Equal weight: {100/len(portfolio):.1f}% per position")
        print("="*70 + "\n")
        
        print("💡 NOTE: This is a momentum-based strategy.")
        print("   Real implementation would include quality, value, and low-vol factors.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTry: pip install --upgrade yfinance")
