# Market Volatility Forecast Tool

A comprehensive time-series volatility forecast tool using GARCH methodology on S&P 500 and bond index data to estimate forward-looking spread risk with interactive visualizations.

## Features

- **GARCH Volatility Modeling**: Uses Generalized Autoregressive Conditional Heteroskedasticity (GARCH) models to forecast future volatility
- **Dual Asset Analysis**: Analyzes both S&P 500 and bond index data simultaneously
- **Spread Risk Calculation**: Estimates forward-looking spread risk between assets
- **Interactive Visualizations**: Beautiful, interactive charts powered by Plotly
- **Customizable Parameters**: Adjustable lookback periods, forecast horizons, and GARCH parameters

## Installation

1. Clone or download this repository

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Adjust the parameters as needed:
   - **Lookback Period**: Number of historical days to use for model training (default: 252 days = 1 year)
   - **Forecast Horizon**: Number of days ahead to forecast (default: 30 days)
   - **GARCH p parameter**: Autoregressive order (default: 1)
   - **GARCH q parameter**: Moving average order (default: 1)

4. Click "Generate Forecast" to run the analysis

## How It Works

1. **Data Fetching**: The tool fetches historical data for:
   - S&P 500 (^GSPC or SPY as fallback)
   - 10-Year Treasury Yield (^TNX or TLT as fallback)

2. **Returns Calculation**: Computes log returns from price data

3. **GARCH Modeling**: Fits separate GARCH models to S&P 500 and bond returns

4. **Volatility Forecasting**: Generates forward-looking volatility forecasts

5. **Spread Risk**: Calculates spread risk using the formula:
   ```
   Spread Risk = √(σ₁² + σ₂² - 2ρσ₁σ₂)
   ```
   Where σ₁ and σ₂ are volatilities and ρ is the correlation coefficient

## Output

The tool provides:

- **Historical Price Charts**: Visual representation of S&P 500 and bond prices
- **Volatility Forecasts**: Forward-looking volatility predictions for both assets
- **Spread Risk Forecast**: Estimated spread risk over the forecast horizon
- **Key Statistics**: Current prices, historical volatilities, correlation, and model fit statistics

## Technical Details

- **Backend**: Flask (Python)
- **GARCH Modeling**: arch library (Python)
- **Data Sources**: Yahoo Finance (yfinance)
- **Visualization**: Plotly.js
- **Frontend**: HTML5, CSS3, JavaScript

## Requirements

- Python 3.8+
- See `requirements.txt` for Python package dependencies

## Notes

- The tool uses publicly available market data and may have rate limits
- GARCH models assume normal distribution of returns
- Forecasts are probabilistic and should be used as estimates, not guarantees
- Spread risk calculations assume linear correlation relationships

## License

This project is provided as-is for educational and research purposes.

