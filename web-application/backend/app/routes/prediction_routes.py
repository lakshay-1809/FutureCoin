from flask import Blueprint, request, jsonify
from app.models.prediction import Prediction
from app.utils.simple_auth import simple_auth_required
from datetime import datetime
import json

prediction_bp = Blueprint('predictions', __name__)

@prediction_bp.route('/predictions', methods=['GET'])
@simple_auth_required
def get_predictions(current_user):
    """Get all predictions for the authenticated user"""
    try:
        user_id = current_user.id
        
        # Get query parameters
        limit = request.args.get('limit', type=int)
        offset = request.args.get('offset', type=int)
        
        predictions = Prediction.get_by_user_id(user_id, limit, offset)
        
        # Convert to dictionaries
        predictions_data = [prediction.to_dict() for prediction in predictions]
        
        return jsonify({
            'success': True,
            'predictions': predictions_data,
            'count': len(predictions_data)
        }), 200
        
    except Exception as e:
        print(f"❌ Error in get_predictions route: {str(e)}")
        print(f"❌ Error type: {type(e)}")
        import traceback
        print(f"❌ Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': f'Error fetching predictions: {str(e)}'
        }), 500

@prediction_bp.route('/predictions', methods=['POST'])
@simple_auth_required
def create_prediction(current_user):
    """Create a new prediction for the authenticated user"""
    try:
        data = request.get_json()
        
        user_id = current_user.id
        
        # Validate required fields
        required_fields = ['symbol', 'period', 'duration', 'currentPrice', 
                          'predictedPrice', 'predictedChange', 'confidence']
        
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Missing required field: {field}'
                }), 400
        
        # Create prediction object
        prediction = Prediction(
            user_id=user_id,
            timestamp=datetime.now(),
            symbol=data['symbol'],
            period=data['period'],
            duration=data['duration'],
            current_price=float(data['currentPrice']),
            predicted_price=float(data['predictedPrice']),
            predicted_change=float(data['predictedChange']),
            confidence=data['confidence'],
            status='pending'
        )
        
        # Save to database
        prediction.save()
        
        return jsonify({
            'success': True,
            'message': 'Prediction created successfully',
            'prediction': prediction.to_dict()
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error creating prediction: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/<prediction_id>', methods=['GET'])
@simple_auth_required
def get_prediction(current_user, prediction_id):
    """Get a specific prediction"""
    try:
        prediction = Prediction.get_by_id(prediction_id, current_user.id)
        
        if not prediction:
            return jsonify({
                'success': False,
                'message': 'Prediction not found'
            }), 404
        
        return jsonify({
            'success': True,
            'prediction': prediction.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching prediction: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/<prediction_id>', methods=['PUT'])
@simple_auth_required
def update_prediction(current_user, prediction_id):
    """Update a prediction (usually with actual results)"""
    try:
        data = request.get_json()
        
        prediction = Prediction.get_by_id(prediction_id, current_user.id)
        
        if not prediction:
            return jsonify({
                'success': False,
                'message': 'Prediction not found'
            }), 404
        
        # Update fields if provided
        if 'actualChange' in data:
            prediction.actual_change = float(data['actualChange'])
        
        if 'accuracy' in data:
            prediction.accuracy = float(data['accuracy'])
        
        if 'status' in data:
            prediction.status = data['status']
        
        # Save changes
        prediction.update()
        
        return jsonify({
            'success': True,
            'message': 'Prediction updated successfully',
            'prediction': prediction.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error updating prediction: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/<prediction_id>', methods=['DELETE'])
@simple_auth_required
def delete_prediction(current_user, prediction_id):
    """Delete a specific prediction"""
    try:
        success = Prediction.delete_by_id(prediction_id, current_user.id)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Prediction not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Prediction deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting prediction: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/clear', methods=['DELETE'])
@simple_auth_required
def clear_predictions(current_user):
    """Delete all predictions for the current user"""
    try:
        count = Prediction.delete_all_by_user_id(current_user.id)
        
        return jsonify({
            'success': True,
            'message': f'Deleted {count} predictions successfully',
            'deleted_count': count
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error clearing predictions: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/stats', methods=['GET'])
@simple_auth_required
def get_prediction_stats(current_user):
    """Get prediction statistics for the current user"""
    try:
        stats = Prediction.get_user_stats(current_user.id)
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error fetching stats: {str(e)}'
        }), 500

@prediction_bp.route('/predictions/export', methods=['GET'])
@simple_auth_required
def export_predictions(current_user):
    """Export all predictions for the current user as JSON"""
    try:
        predictions = Prediction.get_by_user_id(current_user.id)
        predictions_data = [prediction.to_dict() for prediction in predictions]
        
        return jsonify({
            'success': True,
            'predictions': predictions_data,
            'exported_at': datetime.now().isoformat(),
            'user_id': current_user.id
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error exporting predictions: {str(e)}'
        }), 500