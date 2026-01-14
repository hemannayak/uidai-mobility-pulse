import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings

warnings.filterwarnings("ignore")

def generate_forecast(daily_series, days=30):
    """
    Generates a forecast using Holt-Winters Exponential Smoothing.
    Input: daily_series (pd.Series) with DatetimeIndex
    Output: forecast_df (pd.DataFrame) with 'forecast' and 'confidence_interval'
    """
    # Ensure frequency is set
    daily_series = daily_series.asfreq('D').fillna(method='ffill')
    
    # Fit Model (Addictive trend and seasonality)
    # Using Holt-Winters as it handles trend + seasonality better than vanilla ARIMA for this concise timeframe
    try:
        model = ExponentialSmoothing(
            daily_series, 
            trend='add', 
            seasonal='add', 
            seasonal_periods=7  # Weekly seasonality
        ).fit()
        
        forecast = model.forecast(days)
        
        return forecast
    except Exception as e:
        print(f"Forecasting failed: {e}")
        return None
