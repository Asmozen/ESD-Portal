"""
Input Validation Utilities
WHY: Centralized validation prevents bad data from entering the database
"""

import re
from datetime import datetime


class ValidationError(Exception):
    """Custom exception for validation failures"""
    pass


class IonizerValidator:
    """Validates ionizer-related inputs"""
    
    @staticmethod
    def validate_ionizer_id(ionizer_id):
        """
        Validate ionizer ID format
        WHY: Prevents special characters that could cause issues in reports/exports
        """
        if not ionizer_id or not isinstance(ionizer_id, str):
            raise ValidationError("Ionizer ID is required and must be a string")
        
        ionizer_id = ionizer_id.strip()
        
        if len(ionizer_id) < 2:
            raise ValidationError("Ionizer ID must be at least 2 characters long")
        
        if len(ionizer_id) > 50:
            raise ValidationError("Ionizer ID must be 50 characters or less")
        
        # Allow alphanumeric, hyphens, underscores
        if not re.match(r'^[A-Za-z0-9_-]+$', ionizer_id):
            raise ValidationError("Ionizer ID can only contain letters, numbers, hyphens, and underscores")
        
        return ionizer_id
    
    @staticmethod
    def validate_measurement_date(date_str):
        """
        Validate and parse measurement date
        WHY: Ensures consistent date format for querying and reporting
        """
        if not date_str:
            raise ValidationError("Measurement date is required")
        
        try:
            # Accept YYYY-MM-DD format
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Check if date is not in the future
            if date_obj > datetime.now():
                raise ValidationError("Measurement date cannot be in the future")
            
            return date_str
            
        except ValueError:
            raise ValidationError("Invalid date format. Use YYYY-MM-DD")
    
    @staticmethod
    def validate_frequency(frequency):
        """
        Validate frequency value
        WHY: Ensures only valid frequency types are stored
        """
        valid_frequencies = ['Monthly', 'Quarterly', 'Annually']
        
        if frequency not in valid_frequencies:
            raise ValidationError(f"Frequency must be one of: {', '.join(valid_frequencies)}")
        
        return frequency
    
    @staticmethod
    def validate_numeric_measurement(value, param_name, allow_negative=True):
        """
        Validate numeric measurement values
        
        WHY: Ensures data is numeric and within reasonable ranges
        Decay times are always positive, balance can be positive or negative
        """
        try:
            value = float(value)
        except (ValueError, TypeError):
            raise ValidationError(f"{param_name} must be a numeric value")
        
        if not allow_negative and value < 0:
            raise ValidationError(f"{param_name} cannot be negative")
        
        # Sanity check: unreasonably large values likely indicate data entry error
        if abs(value) > 10000:
            raise ValidationError(f"{param_name} value seems unreasonably large: {value}")
        
        return value
    
    @staticmethod
    def validate_measurement_data(data):
        """
        Validate complete measurement dataset
        
        Args:
            data: dict containing ionizer_id, measurement_date, frequency,
                  decay_positive, decay_negative, balance_positive, balance_negative
        
        Returns:
            dict with validated values
        
        WHY: Single validation point for all measurement data
        """
        validated = {}
        
        validated['ionizer_id'] = IonizerValidator.validate_ionizer_id(data.get('ionizer_id'))
        validated['measurement_date'] = IonizerValidator.validate_measurement_date(data.get('measurement_date'))
        validated['frequency'] = IonizerValidator.validate_frequency(data.get('frequency'))
        
        # Decay times must be positive (time cannot be negative)
        validated['decay_positive'] = IonizerValidator.validate_numeric_measurement(
            data.get('decay_positive'), '+Decay', allow_negative=False
        )
        validated['decay_negative'] = IonizerValidator.validate_numeric_measurement(
            data.get('decay_negative'), '-Decay', allow_negative=False
        )
        
        # Balance can be positive or negative (voltage offset)
        validated['balance_positive'] = IonizerValidator.validate_numeric_measurement(
            data.get('balance_positive'), '+Balance', allow_negative=True
        )
        validated['balance_negative'] = IonizerValidator.validate_numeric_measurement(
            data.get('balance_negative'), '-Balance', allow_negative=True
        )
        
        return validated


class ReportValidator:
    """Validates report request parameters"""
    
    @staticmethod
    def validate_date_range(start_date, end_date):
        """
        Validate date range for reports
        WHY: Prevents invalid queries (end before start)
        """
        if start_date and end_date:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            if end < start:
                raise ValidationError("End date cannot be before start date")
        
        return start_date, end_date