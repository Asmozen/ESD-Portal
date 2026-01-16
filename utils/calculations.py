"""
Statistical Calculations for Reports
WHY: Separates calculation logic for testability and reuse
"""

import math
from collections import defaultdict


class StatisticalAnalysis:
    """Provides statistical analysis functions for measurement data"""
    
    @staticmethod
    def calculate_mean(values):
        """
        Calculate arithmetic mean
        WHY: Core statistic for control charts and process monitoring
        """
        if not values:
            return None
        return sum(values) / len(values)
    
    @staticmethod
    def calculate_std_dev(values):
        """
        Calculate sample standard deviation
        WHY: Used for control limit calculations
        """
        if len(values) < 2:
            return None
        
        mean = StatisticalAnalysis.calculate_mean(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return math.sqrt(variance)
    
    @staticmethod
    def calculate_control_limits(values, sigma=3):
        """
        Calculate control chart limits (UCL, LCL)
        
        WHY: Standard control chart uses ±3σ limits (99.7% of data in normal distribution)
        This is fundamental to Statistical Process Control (SPC)
        """
        if len(values) < 2:
            return None, None, None
        
        mean = StatisticalAnalysis.calculate_mean(values)
        std_dev = StatisticalAnalysis.calculate_std_dev(values)
        
        if std_dev is None:
            return mean, None, None
        
        ucl = mean + (sigma * std_dev)
        lcl = mean - (sigma * std_dev)
        
        return mean, ucl, lcl
    
    @staticmethod
    def calculate_histogram_bins(values, num_bins=10):
        """
        Calculate histogram bins and frequencies
        
        WHY: Provides distribution visualization for quality analysis
        Returns bin edges and counts for Chart.js
        """
        if not values:
            return [], []
        
        min_val = min(values)
        max_val = max(values)
        
        # Handle case where all values are the same
        if min_val == max_val:
            return [min_val], [len(values)]
        
        bin_width = (max_val - min_val) / num_bins
        bins = [min_val + i * bin_width for i in range(num_bins + 1)]
        
        # Count values in each bin
        counts = [0] * num_bins
        for value in values:
            # Find which bin this value belongs to
            for i in range(num_bins):
                if bins[i] <= value < bins[i + 1]:
                    counts[i] += 1
                    break
            else:
                # Handle edge case: value equals max_val
                if value == max_val:
                    counts[-1] += 1
        
        # Return bin centers for x-axis labels
        bin_centers = [(bins[i] + bins[i + 1]) / 2 for i in range(num_bins)]
        
        return bin_centers, counts
    
    @staticmethod
    def calculate_trend_data(measurements, parameter):
        """
        Prepare trend data for time-series chart
        
        Args:
            measurements: list of measurement dicts
            parameter: 'decay_positive', 'decay_negative', 'balance_positive', 'balance_negative'
        
        Returns:
            dict with dates and values sorted chronologically
        
        WHY: Trend analysis shows performance over time, critical for predictive maintenance
        """
        if not measurements:
            return {'dates': [], 'values': []}
        
        # Sort by date ascending (oldest first) for proper trend visualization
        sorted_data = sorted(measurements, key=lambda x: x['measurement_date'])
        
        dates = [m['measurement_date'] for m in sorted_data]
        values = [m[parameter] for m in sorted_data]
        
        return {
            'dates': dates,
            'values': values
        }
    
    @staticmethod
    def aggregate_by_parameter(measurements):
        """
        Group measurements by parameter type
        
        WHY: Allows comparison of different parameters (decay vs balance)
        across multiple ionizers or time periods
        """
        aggregated = {
            'decay_positive': [],
            'decay_negative': [],
            'balance_positive': [],
            'balance_negative': []
        }
        
        for m in measurements:
            aggregated['decay_positive'].append(m['decay_positive'])
            aggregated['decay_negative'].append(m['decay_negative'])
            aggregated['balance_positive'].append(m['balance_positive'])
            aggregated['balance_negative'].append(m['balance_negative'])
        
        return aggregated
    
    @staticmethod
    def calculate_summary_statistics(measurements):
        """
        Calculate comprehensive summary statistics
        
        WHY: Provides quick overview for management reports
        """
        if not measurements:
            return None
        
        params = StatisticalAnalysis.aggregate_by_parameter(measurements)
        
        summary = {}
        for param_name, values in params.items():
            if values:
                summary[param_name] = {
                    'count': len(values),
                    'mean': round(StatisticalAnalysis.calculate_mean(values), 2),
                    'std_dev': round(StatisticalAnalysis.calculate_std_dev(values), 2) if len(values) > 1 else None,
                    'min': round(min(values), 2),
                    'max': round(max(values), 2)
                }
        
        return summary