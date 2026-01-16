"""
Report Generation API Routes
WHY: Separates reporting logic from data entry
"""

from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.ionizer import IonizerMeasurement
from models.specifications import SpecificationManager
from utils.calculations import StatisticalAnalysis
from utils.validators import ReportValidator, ValidationError

report_bp = Blueprint('report', __name__, url_prefix='/api/report')


@report_bp.route('/performance', methods=['GET'])
def performance_report():
    """
    Generate performance report with statistical analysis
    
    Query parameters:
        ionizer_id: Specific ionizer (optional, if not provided: all ionizers)
        frequency: Monthly/Quarterly/Annually (required)
        start_date: Start date filter (optional)
        end_date: End date filter (optional)
        parameter: Specific parameter to analyze (optional)
    
    Returns:
        - Trend data (time series)
        - Histogram data (distribution)
        - Control chart data (mean, UCL, LCL)
        - Summary statistics
    
    WHY: Single endpoint provides all data needed for performance visualization
    """
    try:
        ionizer_id = request.args.get('ionizer_id')
        frequency = request.args.get('frequency')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        parameter = request.args.get('parameter', 'decay_positive')
        
        if not frequency:
            return jsonify({
                'success': False,
                'message': 'Frequency parameter is required'
            }), 400
        
        # Validate date range if provided
        if start_date and end_date:
            ReportValidator.validate_date_range(start_date, end_date)
        
        # Fetch measurements
        if ionizer_id:
            measurements = IonizerMeasurement.get_by_ionizer(
                ionizer_id, frequency, start_date, end_date
            )
        else:
            measurements = IonizerMeasurement.get_all(
                frequency, start_date, end_date
            )
        
        if not measurements:
            return jsonify({
                'success': True,
                'message': 'No data found for the specified criteria',
                'data': None
            })
        
        # Calculate trend data
        trend_data = StatisticalAnalysis.calculate_trend_data(measurements, parameter)
        
        # Calculate histogram
        values = [m[parameter] for m in measurements]
        bin_centers, counts = StatisticalAnalysis.calculate_histogram_bins(values)
        
        # Calculate control limits
        mean, ucl, lcl = StatisticalAnalysis.calculate_control_limits(values)
        
        # Calculate summary statistics
        summary = StatisticalAnalysis.calculate_summary_statistics(measurements)
        
        return jsonify({
            'success': True,
            'data': {
                'trend': trend_data,
                'histogram': {
                    'bins': [round(b, 2) for b in bin_centers],
                    'counts': counts
                },
                'control_chart': {
                    'mean': round(mean, 2) if mean else None,
                    'ucl': round(ucl, 2) if ucl else None,
                    'lcl': round(lcl, 2) if lcl else None,
                    'values': [round(v, 2) for v in values],
                    'dates': trend_data['dates']
                },
                'summary': summary,
                'parameter': parameter,
                'record_count': len(measurements)
            }
        })
        
    except ValidationError as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f"Server error: {str(e)}"
        }), 500


@report_bp.route('/checklist', methods=['GET'])
def checklist_report():
    """
    Generate checklist-style report with PASS/FAIL evaluation
    
    Query parameters:
        frequency: Monthly/Quarterly/Annually (required)
        start_date: Start date filter (optional)
        end_date: End date filter (optional)
    
    Returns:
        List of measurements with PASS/FAIL status for each parameter
    
    WHY: Compliance reporting requires clear PASS/FAIL indicators
    """
    try:
        frequency = request.args.get('frequency')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not frequency:
            return jsonify({
                'success': False,
                'message': 'Frequency parameter is required'
            }), 400
        
        # Validate date range if provided
        if start_date and end_date:
            ReportValidator.validate_date_range(start_date, end_date)
        
        # Fetch all measurements for the period
        measurements = IonizerMeasurement.get_all(
            frequency, start_date, end_date
        )
        
        if not measurements:
            return jsonify({
                'success': True,
                'message': 'No data found for the specified criteria',
                'data': []
            })
        
        # Evaluate each measurement against spec limits
        checklist_data = []
        
        for m in measurements:
            evaluation = SpecificationManager.evaluate_measurement({
                'decay_positive': m['decay_positive'],
                'decay_negative': m['decay_negative'],
                'balance_positive': m['balance_positive'],
                'balance_negative': m['balance_negative']
            }, frequency)
            
            checklist_data.append({
                'ionizer_id': m['ionizer_id'],
                'location': m.get('location'),
                'model': m.get('model'),
                'measurement_date': m['measurement_date'],
                'overall_status': evaluation['overall_status'],
                'parameters': evaluation['parameters']
            })
        
        # Calculate pass rate
        total = len(checklist_data)
        passed = sum(1 for item in checklist_data if item['overall_status'] == 'PASS')
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        return jsonify({
            'success': True,
            'data': checklist_data,
            'summary': {
                'total_records': total,
                'passed': passed,
                'failed': total - passed,
                'pass_rate': round(pass_rate, 1)
            }
        })
        
    except ValidationError as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f"Server error: {str(e)}"
        }), 500


@report_bp.route('/specifications', methods=['GET'])
def get_specifications():
    """
    Get current specification limits
    
    Query parameters:
        frequency: Filter by frequency (optional)
    
    WHY: Frontend needs spec limits for display and validation
    """
    try:
        frequency = request.args.get('frequency', 'Monthly')
        
        limits = SpecificationManager.get_limits('Ionizer', frequency)
        
        return jsonify({
            'success': True,
            'limits': limits,
            'frequency': frequency
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500