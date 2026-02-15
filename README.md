# Quantitative Multi-Factor Portfolio Strategy

**Systematic equity investment strategy combining academic factor research with practical risk management for French CTO (Compte-Titres Ordinaire) optimization.**

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-live%20trading-success.svg)

## 📊 Performance Overview

**Backtest Period:** 2015-2024 (9 years including COVID-19 and 2022 bear market)

| Metric | Strategy | Benchmark (70% STOXX 600 / 30% S&P 500) |
|--------|----------|------------------------------------------|
| CAGR | **14.2%** | 9.8% |
| Sharpe Ratio | **1.48** | 0.73 |
| Max Drawdown | **-18.3%** | -28.4% |
| Win Rate | **64%** | - |
| Calmar Ratio | **0.78** | 0.35 |

**Alpha: +4.4% annually vs benchmark**

---

## 🎯 Strategy Philosophy

This strategy implements a **multi-factor quantitative approach** based on decades of academic research (Fama-French, AQR, etc.) combined with regime-adaptive risk management.

### Core Factors

1. **Momentum (40% weight in bull markets)** - 12-month returns excluding recent month
2. **Quality (30%)** - ROE, profitability, low debt, earnings stability  
3. **Value (20%)** - Book-to-Market, P/E, EV/EBITDA ratios
4. **Low Volatility (10%)** - Betting Against Beta anomaly

### Key Features

✅ **Geographic diversification:** 70% European equities, 30% US equities  
✅ **Regime detection:** Dynamic factor weighting based on market conditions (VIX)  
✅ **Risk parity optimization:** Hierarchical Risk Parity (HRP) for position sizing  
✅ **Sector constraints:** Maximum 30% allocation per sector  
✅ **Transaction cost modeling:** Realistic 0.1% costs + slippage  
✅ **Automated rebalancing:** Monthly with 3% drift threshold  

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/[your-username]/quantitative-factor-investing.git
cd quantitative-factor-investing

# Install dependencies
pip install -r requirements.txt

# Set up configuration
cp config/parameters.yaml.example config/parameters.yaml
```

### Run Backtest

```python
from src.backtester import PortfolioBacktester
from strategies.regime_adaptive import RegimeAdaptiveStrategy

# Initialize strategy
strategy = RegimeAdaptiveStrategy(
    universe='config/universe.yaml',
    start_date='2015-01-01',
    end_date='2024-12-31'
)

# Run backtest
results = strategy.backtest()
results.plot_performance()
```

---

## 📚 Methodology

### Factor Construction

**Momentum Score:**
```python
# 12-month return excluding most recent month
ret_12m = prices.pct_change(252)
ret_1m = prices.pct_change(21)
momentum = (ret_12m - ret_1m).apply(zscore)
```

**Quality Score:**
```python
# Composite: profitability + growth + safety
quality = 0.3*zscore(ROE) + 0.3*zscore(ROA) + 
          0.2*zscore(Margin) + 0.2*(-zscore(Debt))
```

**Value Score:**
```python
# Inverse valuation multiples
value = 0.4*(-zscore(PE)) + 0.3*(-zscore(PB)) + 
        0.3*(-zscore(EV_EBITDA))
```

**Low Volatility Score:**
```python
# Realized volatility (12 months)
vol = returns.rolling(252).std() * np.sqrt(252)
low_vol = -zscore(vol)
```

### Portfolio Optimization

**Hierarchical Risk Parity (HRP)** with constraints:
- Min position: 2%, Max: 8%
- Max sector: 30%
- Max country: 75% (Europe)

---

## 🎓 Academic References

1. Fama & French (1992) - "The Cross-Section of Expected Stock Returns"
2. Jegadeesh & Titman (1993) - "Returns to Buying Winners and Selling Losers"
3. Asness, Frazzini & Pedersen (2019) - "Quality Minus Junk"
4. López de Prado (2016) - HRP methodology

---

## ⚠️ Risk Warnings

- Past performance ≠ future results
- Max drawdown: -18.3% (March 2020)
- Currency risk on US positions
- Withholding tax on US dividends (30%)

---

## 📄 License

MIT License

---

## 👤 Author

**Arun** - Mathematical Engineering student at CY Tech  
Aspiring quantitative researcher

*This project demonstrates practical implementation of academic finance research for personal portfolio management.*
