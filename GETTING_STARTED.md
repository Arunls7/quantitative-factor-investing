# Getting Started Guide

## 🚀 Quick Setup (5 minutes)

### 1. Install Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Run Your First Backtest

```bash
# Navigate to project directory
cd quantitative-factor-investing

# Run the strategy
python strategies/regime_adaptive.py
```

This will:
- Download price data for ~200 stocks (EU + US)
- Calculate momentum, quality, value, and low volatility factors
- Detect current market regime (bull/bear/balanced)
- Generate portfolio recommendations with 25 positions

**Expected output:**
```
PORTFOLIO RECOMMENDATIONS
================================================================================

Top 10 Positions:
  ticker  weight  sector          composite_score
  AAPL    7.8%    Technology      2.34
  MSFT    7.2%    Technology      2.21
  ...

Sector Allocation:
  Technology: 28.5%
  Healthcare: 18.2%
  ...
```

---

## 📊 Interactive Notebook

For visualization and exploration, use the Jupyter notebook:

```bash
jupyter notebook notebooks/01_quickstart_example.ipynb
```

This notebook includes:
- Interactive portfolio generation
- Charts and visualizations
- Factor score analysis
- Export signals to CSV

---

## 🎯 What You Can Do Next

### 1. **Customize Strategy Parameters**

Edit `config/parameters.yaml`:

```yaml
portfolio:
  n_positions: 30           # Change from 25 to 30
  max_weight: 0.10         # Increase max position size
  
regime_weights:
  bull:
    momentum: 0.50         # More aggressive momentum in bull markets
```

### 2. **Modify Stock Universe**

Edit `config/universe.yaml` to add/remove stocks:

```yaml
us:
  technology:
    - AAPL
    - MSFT
    - YOUR_STOCK_HERE  # Add your picks
```

### 3. **Backtest the Strategy**

Coming soon: Full backtesting module with performance metrics.

For now, you can manually test different periods by changing dates in the code:

```python
prices = pipeline.download_prices(start_date='2020-01-01', end_date='2023-12-31')
```

---

## 💡 Understanding the Strategy

### The 4 Factors

1. **Momentum (12-1 month)** 
   - Stocks with strong past performance continue to outperform
   - We skip the most recent month to avoid reversal

2. **Quality (Profitability + Safety)**
   - High ROE, ROA, profit margins
   - Low debt levels
   - Stable earnings

3. **Value (Cheap valuations)**
   - Low P/E, P/B, EV/EBITDA
   - Traditional value investing

4. **Low Volatility**
   - Betting Against Beta anomaly
   - Lower risk stocks outperform over time

### Regime Adaptation

The strategy adjusts factor weights based on VIX:

| VIX Level | Regime | Strategy |
|-----------|--------|----------|
| < 15 | Bull | 40% Momentum, 30% Quality |
| 15-25 | Balanced | Equal factor weights |
| > 25 | Bear | 40% Low Vol, 35% Quality |

---

## ⚠️ Important Notes

### Data Downloads

First run will download ~2GB of price data. This may take 5-10 minutes.
Subsequent runs use cached data (updates daily).

### API Rate Limits

- yfinance: Free, no limits for price data
- Fundamentals: Retrieved from yfinance, may be slow for large universes

### Paper Trading First!

**DO NOT invest real money without thorough backtesting.**

Recommended workflow:
1. Backtest 2015-2024 (including COVID)
2. Paper trade for 2-3 months
3. Start with small capital (<5k€)
4. Scale gradually based on performance

---

## 📈 Next Steps

1. ✅ Run the strategy and review positions
2. ⏭️ Explore the Jupyter notebook
3. 📊 Customize parameters to your preferences
4. 🧪 Backtest thoroughly before investing
5. 📝 Document your results

---

## 🆘 Troubleshooting

**Problem:** `ModuleNotFoundError: No module named 'yfinance'`
**Solution:** Run `pip install -r requirements.txt`

**Problem:** "No tickers returned from download"
**Solution:** Check your internet connection, yfinance may be down

**Problem:** "Optimization failed"
**Solution:** Reduce `n_positions` or check for missing price data

---

## 📚 Learning Resources

- [Fama-French Factors](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- [PyPortfolioOpt Documentation](https://pyportfolioopt.readthedocs.io/)
- [Quantopian Lectures (Archive)](https://github.com/quantopian/research_public)

---

**Ready to start? Run:**
```bash
python strategies/regime_adaptive.py
```

Good luck! 🚀
