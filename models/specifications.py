"""
Specification Limits Management
WHY: Centralizes spec logic for PASS/FAIL determination
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from database.db_setup import get_connection


class SpecificationManager:
    """Manages specification limits and PASS/FAIL evaluation"""
    
    @staticmethod
    def get_limits(item_type, frequency):
        """
        Retrieve all specification limits for a given item type and frequency
        WHY: Returns all limits in one query for efficiency
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT parameter, min_limit, max_limit, unit
            FROM specification_limits
            WHERE item_type = ? AND frequency = ?
        ''', (item_type, frequency))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to dictionary for easy lookup
        limits = {}
        for row in rows:
            limits[row['parameter']] = {
                'min': row['min_limit'],
                'max': row['max_limit'],
                'unit': row['unit']
            }
        
        return limits
    
    @staticmethod
    def evaluate_measurement(measurement_data, frequency):
        """
        Evaluate a single measurement against spec limits
        
        Args:
            measurement_data: dict with keys: decay_positive, decay_negative, 
                            balance_positive, balance_negative
            frequency: 'Monthly', 'Quarterly', or 'Annually'
        
        Returns:
            dict with PASS/FAIL status and details for each parameter
        
        WHY: Dynamic evaluation allows spec changes without database migration
        """
        limits = SpecificationManager.get_limits('Ionizer', frequency)
        
        if not limits:
            raise ValueError(f"No specification limits found for frequency: {frequency}")
        
        results = {}
        overall_pass = True
        
        # Map database column names to spec parameter names
        param_mapping = {
            'decay_positive': 'decay_positive',
            'decay_negative': 'decay_negative',
            'balance_positive': 'balance_positive',
            'balance_negative': 'balance_negative'
        }
        
        for db_col, spec_param in param_mapping.items():
            if spec_param not in limits:
                continue
                
            value = measurement_data.get(db_col)
            spec = limits[spec_param]
            
            # Check if value is within limits
            is_pass = spec['min'] <= value <= spec['max']
            overall_pass = overall_pass and is_pass
            
            results[db_col] = {
                'value': value,
                'min_limit': spec['min'],
                'max_limit': spec['max'],
                'unit': spec['unit'],
                'status': 'PASS' if is_pass else 'FAIL'
            }
        
        return {
            'overall_status': 'PASS' if overall_pass else 'FAIL',
            'parameters': results
        }
    
    @staticmethod
    def update_limit(item_type, parameter, frequency, min_limit, max_limit):
        """
        Update a specification limit
        WHY: Allows calibration and adjustment of specs over time
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        from datetime import datetime
        
        cursor.execute('''
            UPDATE specification_limits
            SET min_limit = ?, max_limit = ?, updated_at = ?
            WHERE item_type = ? AND parameter = ? AND frequency = ?
        ''', (min_limit, max_limit, datetime.now().isoformat(), 
              item_type, parameter, frequency))
        
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        
        return affected > 0