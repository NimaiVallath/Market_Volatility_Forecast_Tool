from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import yfinance as yf
import pandas as pd
import numpy as np
from arch import arch_model
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)

def fetch_sp500_data(start_date, end_date):
    """Fetch S&P 500 data from Yahoo Finance"""
    try:
        ticker = yf.Ticker("^GSPC")
        data = ticker.history(start=start_date, end=end_date)
        if data.empty:
            # Fallback to SPY if GSPC fails
            ticker = yf.Ticker("SPY")
            data = ticker.history(start=start_date, end=end_date)
        return data['Close']
    except Exception as e:
        print(f"Error fetching S&P 500 data: {e}")
        return None

def fetch_bond_data(start_date, end_date):
    """Fetch 10-Year Treasury Bond data (using TLT as proxy)"""
    try:
        ticker = yf.Ticker("^TNX")  # 10-Year Treasury Yield
        data = ticker.history(start=start_date, end=end_date)
        if data.empty:
            # Fallback to TLT (20+ Year Treasury Bond ETF)
            ticker = yf.Ticker("TLT")
            data = ticker.history(start=start_date, end=end_date)
        return data['Close']
    except Exception as e:
        print(f"Error fetching bond data: {e}")
        return None

def calculate_returns(prices):
    """Calculate log returns"""
    return np.log(prices / prices.shift(1)).dropna() * 100

def fit_garch_model(returns, p=1, q=1):
    """Fit GARCH(p,q) model to returns"""
    try:
        model = arch_model(returns, vol='Garch', p=p, q=q, dist='normal')
        fitted_model = model.fit(disp='off', show_warning=False)
        return fitted_model
    except Exception as e:
        print(f"Error fitting GARCH model: {e}")
        return None

def forecast_volatility(model, horizon=30):
    """Forecast volatility for the next N days"""
    try:
        forecast = model.forecast(horizon=horizon, reindex=False)
        conditional_volatility = np.sqrt(forecast.variance.values[-1, :])
        return conditional_volatility
    except Exception as e:
        print(f"Error forecasting volatility: {e}")
        return None

def calculate_spread_risk(sp500_vol, bond_vol, correlation):
    """Calculate spread risk between S&P 500 and bonds"""
    # Spread risk = sqrt(vol1^2 + vol2^2 - 2*corr*vol1*vol2)
    spread_risk = np.sqrt(sp500_vol**2 + bond_vol**2 - 2 * correlation * sp500_vol * bond_vol)
    return spread_risk

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/forecast', methods=['POST'])
def get_forecast():
    """API endpoint for volatility forecasting"""
    try:
        data = request.json
        lookback_days = data.get('lookback_days', 252)  # Default 1 year
        forecast_horizon = data.get('forecast_horizon', 30)  # Default 30 days
        garch_p = data.get('garch_p', 1)
        garch_q = data.get('garch_q', 1)
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=lookback_days + 50)  # Extra buffer
        
        # Fetch data
        sp500_prices = fetch_sp500_data(start_date.strftime('%Y-%m-%d'), 
                                        end_date.strftime('%Y-%m-%d'))
        bond_prices = fetch_bond_data(start_date.strftime('%Y-%m-%d'), 
                                     end_date.strftime('%Y-%m-%d'))
        
        if sp500_prices is None or bond_prices is None or sp500_prices.empty or bond_prices.empty:
            return jsonify({'error': 'Failed to fetch market data'}), 500
        
        # Align data by date
        aligned_data = pd.DataFrame({
            'SP500': sp500_prices,
            'Bond': bond_prices
        }).dropna()
        
        if len(aligned_data) < 100:
            return jsonify({'error': 'Insufficient data for analysis'}), 500
        
        # Calculate returns
        sp500_returns = calculate_returns(aligned_data['SP500'])
        bond_returns = calculate_returns(aligned_data['Bond'])
        
        # Align returns
        returns_df = pd.DataFrame({
            'SP500': sp500_returns,
            'Bond': bond_returns
        }).dropna()
        
        if len(returns_df) < 50:
            return jsonify({'error': 'Insufficient returns data'}), 500
        
        # Calculate correlation
        correlation = returns_df['SP500'].corr(returns_df['Bond'])
        
        # Fit GARCH models
        sp500_model = fit_garch_model(returns_df['SP500'], p=garch_p, q=garch_q)
        bond_model = fit_garch_model(returns_df['Bond'], p=garch_p, q=garch_q)
        
        if sp500_model is None or bond_model is None:
            return jsonify({'error': 'Failed to fit GARCH models'}), 500
        
        # Forecast volatility
        sp500_vol_forecast = forecast_volatility(sp500_model, horizon=forecast_horizon)
        bond_vol_forecast = forecast_volatility(bond_model, horizon=forecast_horizon)
        
        if sp500_vol_forecast is None or bond_vol_forecast is None:
            return jsonify({'error': 'Failed to generate volatility forecasts'}), 500
        
        # Calculate historical volatility for comparison
        sp500_historical_vol = returns_df['SP500'].std() * np.sqrt(252)
        bond_historical_vol = returns_df['Bond'].std() * np.sqrt(252)
        
        # Calculate spread risk
        spread_risk = calculate_spread_risk(sp500_vol_forecast, bond_vol_forecast, correlation)
        
        # Prepare response
        forecast_dates = pd.date_range(
            start=aligned_data.index[-1] + timedelta(days=1),
            periods=forecast_horizon,
            freq='D'
        )
        
        response = {
            'success': True,
            'data': {
                'dates': [d.strftime('%Y-%m-%d') for d in aligned_data.index[-100:]],
                'sp500_prices': aligned_data['SP500'].tail(100).tolist(),
                'bond_prices': aligned_data['Bond'].tail(100).tolist(),
                'forecast_dates': [d.strftime('%Y-%m-%d') for d in forecast_dates],
                'sp500_vol_forecast': sp500_vol_forecast.tolist(),
                'bond_vol_forecast': bond_vol_forecast.tolist(),
                'spread_risk': spread_risk.tolist(),
                'historical_stats': {
                    'sp500_historical_vol': float(sp500_historical_vol),
                    'bond_historical_vol': float(bond_historical_vol),
                    'correlation': float(correlation),
                    'sp500_current_price': float(aligned_data['SP500'].iloc[-1]),
                    'bond_current_price': float(aligned_data['Bond'].iloc[-1])
                },
                'model_stats': {
                    'sp500_aic': float(sp500_model.aic),
                    'bond_aic': float(bond_model.aic),
                    'sp500_loglikelihood': float(sp500_model.loglikelihood),
                    'bond_loglikelihood': float(bond_model.loglikelihood)
                }
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error in forecast endpoint: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

