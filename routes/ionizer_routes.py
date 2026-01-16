"""
Ionizer CRUD API Routes
WHY: RESTful API design for data operations
"""

from flask import Blueprint, request, jsonify
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from models.ionizer import Ionizer, IonizerMeasurement
from utils.validators import IonizerValidator, ValidationError

ionizer_bp = Blueprint('ionizer', __name__, url_prefix='/api/ionizer')


@ionizer_bp.route('/register', methods=['POST'])
def register_ionizer():
    """
    Register a new ionizer
    
    Request body:
        {
            "ionizer_id": "ION-001",
            "location": "Assembly Line 1",  // optional
            "model": "StaticMaster XL"      // optional
        }
    
    WHY POST: Creating a new resource
    """
    try:
        data = request.get_json()
        
        # Validate ionizer ID
        ionizer_id = IonizerValidator.validate_ionizer_id(data.get('ionizer_id'))
        location = data.get('location', '').strip() or None
        model = data.get('model', '').strip() or None
        
        success, message = Ionizer.create(ionizer_id, location, model)
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'ionizer_id': ionizer_id
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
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


@ionizer_bp.route('/list', methods=['GET'])
def list_ionizers():
    """
    Get all registered ionizers
    
    WHY: Used to populate dropdown menus in UI
    """
    try:
        ionizers = Ionizer.get_all()
        return jsonify({
            'success': True,
            'ionizers': ionizers,
            'count': len(ionizers)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@ionizer_bp.route('/<ionizer_id>', methods=['GET'])
def get_ionizer(ionizer_id):
    """
    Get details of a specific ionizer
    
    WHY: Allows viewing/editing ionizer metadata
    """
    try:
        ionizer = Ionizer.get_by_id(ionizer_id)
        
        if ionizer:
            return jsonify({
                'success': True,
                'ionizer': ionizer
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Ionizer not found'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@ionizer_bp.route('/measurement', methods=['POST'])
def add_measurement():
    """
    Add a new measurement for an ionizer
    
    Request body:
        {
            "ionizer_id": "ION-001",
            "measurement_date": "2024-12-15",
            "frequency": "Monthly",
            "decay_positive": 5.2,
            "decay_negative": 4.8,
            "balance_positive": 10.5,
            "balance_negative": -8.3
        }
    
    WHY: Primary data entry endpoint
    """
    try:
        data = request.get_json()
        
        # Validate all inputs
        validated = IonizerValidator.validate_measurement_data(data)
        
        # Save to database
        success, message = IonizerMeasurement.create(
            validated['ionizer_id'],
            validated['measurement_date'],
            validated['frequency'],
            validated['decay_positive'],
            validated['decay_negative'],
            validated['balance_positive'],
            validated['balance_negative']
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': message
            }), 201
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 400
            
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


@ionizer_bp.route('/measurements/<ionizer_id>', methods=['GET'])
def get_measurements(ionizer_id):
    """
    Get all measurements for a specific ionizer
    
    Query parameters:
        frequency: Filter by frequency (optional)
        start_date: Filter by start date (optional)
        end_date: Filter by end date (optional)
    
    WHY: Used for individual ionizer performance tracking
    """
    try:
        frequency = request.args.get('frequency')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        measurements = IonizerMeasurement.get_by_ionizer(
            ionizer_id, frequency, start_date, end_date
        )
        
        return jsonify({
            'success': True,
            'measurements': measurements,
            'count': len(measurements)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@ionizer_bp.route('/measurement/<int:measurement_id>', methods=['DELETE'])
def delete_measurement(measurement_id):
    """
    Delete a measurement (for error correction)
    
    WHY: Allows fixing data entry mistakes
    """
    try:
        success = IonizerMeasurement.delete(measurement_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Measurement deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Measurement not found'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500