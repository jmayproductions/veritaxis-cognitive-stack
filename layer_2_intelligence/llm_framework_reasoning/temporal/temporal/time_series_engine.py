"""
Time Series Engine Module
=========================

Comprehensive time series analysis engine from Veritaxis documentation.
Handles temporal data processing, analysis, and LLM session intelligence.
"""

from typing import Any, Dict, List, Optional, Union, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from ..base_module import BaseModule

class TimeSeriesEngineModule(BaseModule):
    """Complete time series analysis engine for LLM temporal intelligence"""
    
    def __init__(self):
        super().__init__(
            name="time_series_engine",
            version="1.0.0",
            category="temporal"
        )
        self.description = "Time series analysis for LLM session tracking and temporal pattern recognition"
        self.required_inputs = ["time_data"]
        self.dependencies = ["pandas", "numpy", "statsmodels"]
        self.tags = ["time-series", "temporal", "forecasting", "sessions", "patterns"]
        
        # Frequency mappings for time series
        self.frequency_mappings = {
            "minute": "T",
            "hourly": "H", 
            "daily": "D",
            "weekly": "W",
            "monthly": "M",
            "quarterly": "Q",
            "yearly": "Y"
        }
        
        # Common time series patterns for LLM applications
        self.llm_patterns = {
            "session_tracking": {
                "frequency": "H",
                "window": 24,
                "decomposition_period": 7,
                "forecast_steps": 12
            },
            "token_usage": {
                "frequency": "D",
                "window": 7,
                "decomposition_period": 30,
                "forecast_steps": 7
            },
            "prompt_load": {
                "frequency": "T",
                "window": 60,
                "decomposition_period": 1440,  # Daily cycle
                "forecast_steps": 30
            },
            "output_quality": {
                "frequency": "H",
                "window": 12,
                "decomposition_period": 24,
                "forecast_steps": 6
            }
        }
        
    def execute(self, inputs: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute time series analysis"""
        try:
            time_data = inputs["time_data"]
            config = config or {}
            
            # Parse and prepare time series data
            ts_data = self._prepare_time_series(time_data, config)
            
            # Perform descriptive analysis
            descriptive_analysis = self._analyze_descriptive_stats(ts_data)
            
            # Detect patterns and seasonality
            pattern_analysis = self._analyze_patterns(ts_data, config)
            
            # Perform decomposition
            decomposition_analysis = self._perform_decomposition(ts_data, config)
            
            # Generate forecasts
            forecast_analysis = self._generate_forecasts(ts_data, config)
            
            # Analyze drift and anomalies
            drift_analysis = self._analyze_drift(ts_data, config)
            
            # Generate LLM-specific insights
            llm_insights = self._generate_llm_insights(ts_data, pattern_analysis, forecast_analysis)
            
            # Create temporal intelligence summary
            temporal_intelligence = self._create_temporal_intelligence(
                ts_data, descriptive_analysis, pattern_analysis,
                decomposition_analysis, forecast_analysis, drift_analysis
            )
            
            output = {
                "time_series_data": self._serialize_time_series(ts_data),
                "descriptive_analysis": descriptive_analysis,
                "pattern_analysis": pattern_analysis,
                "decomposition_analysis": decomposition_analysis,
                "forecast_analysis": forecast_analysis,
                "drift_analysis": drift_analysis,
                "llm_insights": llm_insights,
                "temporal_intelligence": temporal_intelligence,
                "processing_metadata": self._get_processing_metadata(ts_data, config)
            }
            
            self.log_execution(inputs, output, True)
            return self.format_output(output)
            
        except Exception as e:
            error_output = {"error": str(e), "step": "time_series_analysis"}
            self.log_execution(inputs, error_output, False)
            return self.format_output(error_output, "error")
    
    def _prepare_time_series(self, data: Union[Dict, List, pd.DataFrame], config: Dict) -> pd.Series:
        """Prepare time series data for analysis"""
        
        if isinstance(data, dict):
            # Convert dict to pandas Series
            if "timestamps" in data and "values" in data:
                timestamps = pd.to_datetime(data["timestamps"])
                values = data["values"]
                ts = pd.Series(values, index=timestamps)
            else:
                # Assume keys are timestamps
                timestamps = pd.to_datetime(list(data.keys()))
                values = list(data.values())
                ts = pd.Series(values, index=timestamps)
        
        elif isinstance(data, list):
            # Generate timestamp index
            start_date = config.get("start_date", datetime.now() - timedelta(days=len(data)))
            freq = config.get("frequency", "D")
            
            if isinstance(start_date, str):
                start_date = pd.to_datetime(start_date)
            
            timestamps = pd.date_range(start=start_date, periods=len(data), freq=freq)
            ts = pd.Series(data, index=timestamps)
        
        elif isinstance(data, pd.DataFrame):
            # Extract time series from DataFrame
            time_col = config.get("time_column", data.select_dtypes(include=['datetime64']).columns[0])
            value_col = config.get("value_column", data.select_dtypes(include=[np.number]).columns[0])
            
            ts = data.set_index(time_col)[value_col]
        
        elif isinstance(data, pd.Series):
            ts = data.copy()
        
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")
        
        # Ensure datetime index
        if not isinstance(ts.index, pd.DatetimeIndex):
            ts.index = pd.to_datetime(ts.index)
        
        # Sort by time
        ts = ts.sort_index()
        
        # Handle missing values
        fill_method = config.get("fill_method", "forward")
        if fill_method == "forward":
            ts = ts.fillna(method='ffill')
        elif fill_method == "backward":
            ts = ts.fillna(method='bfill')
        elif fill_method == "interpolate":
            ts = ts.interpolate()
        elif fill_method == "drop":
            ts = ts.dropna()
        
        return ts
    
    def _analyze_descriptive_stats(self, ts: pd.Series) -> Dict[str, Any]:
        """Analyze descriptive statistics of time series"""
        stats = {
            "count": len(ts),
            "mean": float(ts.mean()),
            "std": float(ts.std()),
            "min": float(ts.min()),
            "max": float(ts.max()),
            "median": float(ts.median()),
            "skewness": float(ts.skew()),
            "kurtosis": float(ts.kurtosis()),
            "variance": float(ts.var())
        }
        
        # Time span analysis
        time_span = ts.index.max() - ts.index.min()
        stats["time_span_days"] = time_span.days
        stats["start_date"] = ts.index.min().isoformat()
        stats["end_date"] = ts.index.max().isoformat()
        
        # Frequency analysis
        freq = pd.infer_freq(ts.index)
        stats["inferred_frequency"] = freq
        
        # Missing data analysis
        stats["missing_values"] = int(ts.isna().sum())
        stats["missing_percentage"] = float(ts.isna().sum() / len(ts) * 100)
        
        return stats
    
    def _analyze_patterns(self, ts: pd.Series, config: Dict) -> Dict[str, Any]:
        """Analyze patterns in time series data"""
        patterns = {}
        
        # Trend analysis using rolling means
        window_sizes = config.get("trend_windows", [7, 30, 90])
        trends = {}
        
        for window in window_sizes:
            if len(ts) >= window:
                rolling_mean = ts.rolling(window=window).mean()
                trend_direction = "increasing" if rolling_mean.iloc[-1] > rolling_mean.iloc[window] else "decreasing"
                trend_strength = abs(rolling_mean.iloc[-1] - rolling_mean.iloc[window]) / rolling_mean.iloc[window]
                
                trends[f"{window}_day"] = {
                    "direction": trend_direction,
                    "strength": float(trend_strength),
                    "current_value": float(rolling_mean.iloc[-1])
                }
        
        patterns["trends"] = trends
        
        # Volatility analysis
        rolling_std = ts.rolling(window=min(30, len(ts)//4)).std()
        patterns["volatility"] = {
            "current": float(rolling_std.iloc[-1]) if not rolling_std.empty else 0.0,
            "average": float(rolling_std.mean()) if not rolling_std.empty else 0.0,
            "trend": "increasing" if len(rolling_std) > 1 and rolling_std.iloc[-1] > rolling_std.mean() else "stable"
        }
        
        # Cycle detection
        patterns["cycles"] = self._detect_cycles(ts)
        
        # Peak and trough analysis
        patterns["extremes"] = self._analyze_extremes(ts)
        
        return patterns
    
    def _perform_decomposition(self, ts: pd.Series, config: Dict) -> Dict[str, Any]:
        """Perform time series decomposition"""
        try:
            from statsmodels.tsa.seasonal import seasonal_decompose
            
            # Determine period for decomposition
            period = config.get("decomposition_period")
            if not period:
                # Auto-detect period based on frequency
                freq = pd.infer_freq(ts.index)
                if freq:
                    if "D" in freq:
                        period = 7  # Weekly seasonality for daily data
                    elif "H" in freq:
                        period = 24  # Daily seasonality for hourly data
                    elif "T" in freq:
                        period = 60  # Hourly seasonality for minute data
                    else:
                        period = min(12, len(ts) // 4)  # Generic fallback
                else:
                    period = min(12, len(ts) // 4)
            
            # Ensure we have enough data for decomposition
            if len(ts) < 2 * period:
                return {"error": "Insufficient data for decomposition", "required_length": 2 * period}
            
            # Perform decomposition
            decomposition = seasonal_decompose(ts, model='additive', period=period)
            
            result = {
                "period": period,
                "trend": {
                    "values": decomposition.trend.dropna().tolist(),
                    "timestamps": decomposition.trend.dropna().index.tolist(),
                    "strength": float(decomposition.trend.var() / ts.var()) if ts.var() > 0 else 0.0
                },
                "seasonal": {
                    "values": decomposition.seasonal.tolist(),
                    "timestamps": decomposition.seasonal.index.tolist(),
                    "strength": float(decomposition.seasonal.var() / ts.var()) if ts.var() > 0 else 0.0
                },
                "residual": {
                    "values": decomposition.resid.dropna().tolist(),
                    "timestamps": decomposition.resid.dropna().index.tolist(),
                    "noise_level": float(decomposition.resid.std()) if not decomposition.resid.empty else 0.0
                }
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Decomposition failed: {str(e)}"}
    
    def _generate_forecasts(self, ts: pd.Series, config: Dict) -> Dict[str, Any]:
        """Generate forecasts using multiple methods"""
        forecasts = {}
        forecast_steps = config.get("forecast_steps", min(10, len(ts) // 4))
        
        # Simple moving average forecast
        window = min(config.get("ma_window", 5), len(ts) // 2)
        ma_forecast = ts.rolling(window=window).mean().iloc[-1]
        
        forecasts["moving_average"] = {
            "method": "Simple Moving Average",
            "window": window,
            "forecast": [float(ma_forecast)] * forecast_steps,
            "confidence": "low"
        }
        
        # Linear trend forecast
        try:
            from scipy import stats
            x = np.arange(len(ts))
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, ts.values)
            
            future_x = np.arange(len(ts), len(ts) + forecast_steps)
            linear_forecast = slope * future_x + intercept
            
            forecasts["linear_trend"] = {
                "method": "Linear Trend",
                "slope": float(slope),
                "r_squared": float(r_value ** 2),
                "forecast": linear_forecast.tolist(),
                "confidence": "medium" if r_value ** 2 > 0.5 else "low"
            }
        except Exception:
            pass
        
        # Exponential smoothing
        try:
            alpha = config.get("smoothing_alpha", 0.3)
            exponential_forecast = ts.ewm(alpha=alpha).mean().iloc[-1]
            
            forecasts["exponential_smoothing"] = {
                "method": "Exponential Smoothing",
                "alpha": alpha,
                "forecast": [float(exponential_forecast)] * forecast_steps,
                "confidence": "medium"
            }
        except Exception:
            pass
        
        return forecasts
    
    def _analyze_drift(self, ts: pd.Series, config: Dict) -> Dict[str, Any]:
        """Analyze drift and anomalies in time series"""
        drift_analysis = {}
        
        # Rolling statistics for drift detection
        window = min(config.get("drift_window", 30), len(ts) // 3)
        
        if window >= 2:
            rolling_mean = ts.rolling(window=window).mean()
            rolling_std = ts.rolling(window=window).std()
            
            # Mean drift
            if len(rolling_mean.dropna()) > 1:
                mean_drift = rolling_mean.iloc[-1] - rolling_mean.iloc[window]
                drift_analysis["mean_drift"] = {
                    "absolute": float(mean_drift),
                    "relative": float(mean_drift / rolling_mean.iloc[window]) if rolling_mean.iloc[window] != 0 else 0.0,
                    "direction": "upward" if mean_drift > 0 else "downward" if mean_drift < 0 else "stable"
                }
            
            # Variance drift
            if len(rolling_std.dropna()) > 1:
                std_drift = rolling_std.iloc[-1] - rolling_std.iloc[window]
                drift_analysis["variance_drift"] = {
                    "absolute": float(std_drift),
                    "direction": "increasing" if std_drift > 0 else "decreasing" if std_drift < 0 else "stable"
                }
        
        # Anomaly detection using z-score
        z_scores = np.abs((ts - ts.mean()) / ts.std())
        anomaly_threshold = config.get("anomaly_threshold", 3.0)
        anomalies = z_scores > anomaly_threshold
        
        drift_analysis["anomalies"] = {
            "count": int(anomalies.sum()),
            "percentage": float(anomalies.sum() / len(ts) * 100),
            "threshold": anomaly_threshold,
            "timestamps": ts[anomalies].index.tolist(),
            "values": ts[anomalies].tolist()
        }
        
        return drift_analysis
    
    def _detect_cycles(self, ts: pd.Series) -> Dict[str, Any]:
        """Detect cyclical patterns in time series"""
        try:
            from scipy.fft import fft, fftfreq
            
            # FFT for frequency analysis
            fft_values = fft(ts.values)
            freqs = fftfreq(len(ts))
            
            # Find dominant frequencies
            power = np.abs(fft_values) ** 2
            dominant_freq_idx = np.argsort(power)[-5:]  # Top 5 frequencies
            
            cycles = []
            for idx in dominant_freq_idx:
                if freqs[idx] > 0:  # Only positive frequencies
                    period = 1 / freqs[idx]
                    cycles.append({
                        "period": float(period),
                        "frequency": float(freqs[idx]),
                        "power": float(power[idx])
                    })
            
            return {"detected_cycles": cycles}
            
        except Exception:
            return {"detected_cycles": []}
    
    def _analyze_extremes(self, ts: pd.Series) -> Dict[str, Any]:
        """Analyze peaks and troughs in time series"""
        try:
            from scipy.signal import find_peaks
            
            # Find peaks and troughs
            peaks, _ = find_peaks(ts.values)
            troughs, _ = find_peaks(-ts.values)
            
            extremes = {
                "peaks": {
                    "count": len(peaks),
                    "timestamps": ts.iloc[peaks].index.tolist(),
                    "values": ts.iloc[peaks].tolist(),
                    "average_value": float(ts.iloc[peaks].mean()) if len(peaks) > 0 else None
                },
                "troughs": {
                    "count": len(troughs),
                    "timestamps": ts.iloc[troughs].index.tolist(),
                    "values": ts.iloc[troughs].tolist(),
                    "average_value": float(ts.iloc[troughs].mean()) if len(troughs) > 0 else None
                }
            }
            
            # Calculate average distance between extremes
            if len(peaks) > 1:
                peak_distances = np.diff([ts.index.get_loc(peak) for peak in ts.iloc[peaks].index])
                extremes["peaks"]["average_distance"] = float(np.mean(peak_distances))
            
            if len(troughs) > 1:
                trough_distances = np.diff([ts.index.get_loc(trough) for trough in ts.iloc[troughs].index])
                extremes["troughs"]["average_distance"] = float(np.mean(trough_distances))
            
            return extremes
            
        except Exception:
            return {"peaks": {"count": 0}, "troughs": {"count": 0}}
    
    def _generate_llm_insights(self, ts: pd.Series, patterns: Dict, forecasts: Dict) -> Dict[str, Any]:
        """Generate LLM-specific temporal insights"""
        insights = {}
        
        # Session load insights
        if "trends" in patterns:
            current_trend = patterns["trends"].get("7_day", {})
            if current_trend.get("direction") == "increasing":
                insights["session_load"] = "Increasing session load detected - consider scaling"
            elif current_trend.get("direction") == "decreasing":
                insights["session_load"] = "Decreasing session load - potential optimization opportunity"
            else:
                insights["session_load"] = "Stable session load"
        
        # Quality drift insights
        if "variance_drift" in patterns.get("volatility", {}):
            variance_trend = patterns["volatility"]["trend"]
            if variance_trend == "increasing":
                insights["output_consistency"] = "Output consistency declining - review model performance"
            else:
                insights["output_consistency"] = "Output consistency stable"
        
        # Forecasting insights
        if forecasts:
            best_forecast = max(forecasts.values(), key=lambda x: x.get("confidence", "low") == "high")
            insights["forecast_recommendation"] = f"Use {best_forecast['method']} for prediction"
        
        # Anomaly insights
        patterns_vol = patterns.get("volatility", {})
        if patterns_vol.get("current", 0) > patterns_vol.get("average", 0) * 1.5:
            insights["anomaly_warning"] = "Current volatility significantly above average"
        
        return insights
    
    def _create_temporal_intelligence(self, ts: pd.Series, descriptive: Dict, 
                                    patterns: Dict, decomposition: Dict,
                                    forecasts: Dict, drift: Dict) -> Dict[str, Any]:
        """Create comprehensive temporal intelligence summary"""
        intelligence = {
            "data_quality": {
                "completeness": 100 - descriptive["missing_percentage"],
                "stability": "stable" if drift.get("mean_drift", {}).get("direction") == "stable" else "unstable",
                "reliability": "high" if descriptive["std"] / descriptive["mean"] < 0.5 else "moderate"
            },
            "temporal_patterns": {
                "trend_strength": max((t.get("strength", 0) for t in patterns.get("trends", {}).values()), default=0),
                "seasonality_detected": len(decomposition.get("seasonal", {}).get("values", [])) > 0,
                "cycle_count": len(patterns.get("cycles", {}).get("detected_cycles", [])),
                "anomaly_rate": drift.get("anomalies", {}).get("percentage", 0)
            },
            "predictability": {
                "forecast_confidence": self._assess_forecast_confidence(forecasts),
                "pattern_regularity": self._assess_pattern_regularity(patterns),
                "noise_level": decomposition.get("residual", {}).get("noise_level", float('inf'))
            },
            "recommendations": self._generate_temporal_recommendations(
                descriptive, patterns, decomposition, forecasts, drift
            )
        }
        
        return intelligence
    
    def _assess_forecast_confidence(self, forecasts: Dict) -> str:
        """Assess overall forecast confidence"""
        if not forecasts:
            return "none"
        
        confidence_levels = [f.get("confidence", "low") for f in forecasts.values()]
        if "high" in confidence_levels:
            return "high"
        elif "medium" in confidence_levels:
            return "medium"
        else:
            return "low"
    
    def _assess_pattern_regularity(self, patterns: Dict) -> str:
        """Assess regularity of temporal patterns"""
        cycles = patterns.get("cycles", {}).get("detected_cycles", [])
        extremes = patterns.get("extremes", {})
        
        if len(cycles) > 2:
            return "high"
        elif extremes.get("peaks", {}).get("count", 0) > 5:
            return "medium"
        else:
            return "low"
    
    def _generate_temporal_recommendations(self, descriptive: Dict, patterns: Dict,
                                         decomposition: Dict, forecasts: Dict,
                                         drift: Dict) -> List[str]:
        """Generate temporal analysis recommendations"""
        recommendations = []
        
        # Data quality recommendations
        if descriptive["missing_percentage"] > 10:
            recommendations.append("High missing data rate - improve data collection consistency")
        
        # Pattern recommendations
        if patterns.get("volatility", {}).get("trend") == "increasing":
            recommendations.append("Increasing volatility detected - investigate causes")
        
        # Forecast recommendations
        forecast_confidence = self._assess_forecast_confidence(forecasts)
        if forecast_confidence == "low":
            recommendations.append("Low forecast confidence - collect more data or use ensemble methods")
        
        # Drift recommendations
        anomaly_rate = drift.get("anomalies", {}).get("percentage", 0)
        if anomaly_rate > 5:
            recommendations.append("High anomaly rate - review data quality and model performance")
        
        # Seasonality recommendations
        if decomposition.get("seasonal", {}).get("strength", 0) > 0.3:
            recommendations.append("Strong seasonality detected - incorporate seasonal adjustments")
        
        return recommendations[:5]  # Top 5 recommendations
    
    def _serialize_time_series(self, ts: pd.Series) -> Dict[str, Any]:
        """Serialize time series data for output"""
        return {
            "timestamps": ts.index.tolist(),
            "values": ts.tolist(),
            "length": len(ts),
            "frequency": pd.infer_freq(ts.index),
            "start_date": ts.index.min().isoformat(),
            "end_date": ts.index.max().isoformat()
        }
    
    def _get_processing_metadata(self, ts: pd.Series, config: Dict) -> Dict[str, Any]:
        """Get processing metadata"""
        return {
            "processing_version": self.version,
            "data_points": len(ts),
            "time_span": (ts.index.max() - ts.index.min()).days,
            "config_used": config,
            "processing_timestamp": datetime.now().isoformat()
        }
    
    def create_session_tracker(self, frequency: str = "hourly") -> str:
        """Generate session tracking code"""
        freq = self.frequency_mappings.get(frequency, "H")
        pattern_config = self.llm_patterns.get("session_tracking", {})
        
        code = f"""
# LLM Session Tracking Time Series
import pandas as pd
import numpy as np

def track_sessions(session_data):
    '''Track LLM session patterns over time'''
    
    # Create time series
    ts = pd.Series(session_data['counts'], index=pd.to_datetime(session_data['timestamps']))
    ts = ts.resample('{freq}').sum()  # {frequency} aggregation
    
    # Rolling analysis
    rolling_avg = ts.rolling(window={pattern_config['window']}).mean()
    
    # Drift detection
    current_avg = rolling_avg.iloc[-{pattern_config['window']//2}:].mean()
    baseline_avg = rolling_avg.iloc[:{pattern_config['window']//2}].mean()
    drift = (current_avg - baseline_avg) / baseline_avg * 100
    
    return {{
        'time_series': ts,
        'rolling_average': rolling_avg,
        'drift_percentage': drift,
        'trend': 'increasing' if drift > 5 else 'decreasing' if drift < -5 else 'stable'
    }}
"""
        return code
    
    def get_temporal_report(self, temporal_data: Dict) -> str:
        """Generate human-readable temporal analysis report"""
        intelligence = temporal_data["temporal_intelligence"]
        descriptive = temporal_data["descriptive_analysis"]
        
        report = f"""
Temporal Analysis Report
=======================
Data Overview:
- Time Span: {descriptive['time_span_days']} days
- Data Points: {descriptive['count']}
- Frequency: {descriptive.get('inferred_frequency', 'Unknown')}
- Missing Data: {descriptive['missing_percentage']:.1f}%

Data Quality Assessment:
- Completeness: {intelligence['data_quality']['completeness']:.1f}%
- Stability: {intelligence['data_quality']['stability']}
- Reliability: {intelligence['data_quality']['reliability']}

Pattern Analysis:
- Trend Strength: {intelligence['temporal_patterns']['trend_strength']:.3f}
- Seasonality: {'Detected' if intelligence['temporal_patterns']['seasonality_detected'] else 'Not Detected'}
- Anomaly Rate: {intelligence['temporal_patterns']['anomaly_rate']:.1f}%

Predictability:
- Forecast Confidence: {intelligence['predictability']['forecast_confidence']}
- Pattern Regularity: {intelligence['predictability']['pattern_regularity']}

Recommendations:
{chr(10).join(f"• {rec}" for rec in intelligence['recommendations'])}
"""
        return report