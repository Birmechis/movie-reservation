from flask import Blueprint, request, jsonify, session
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.users_service import register_user, authenticate_user, refresh_user_token

auth_bp = Blueprint("auth", __name__)

@auth_bp.route('/signup', methods=['POST'])
def signup():

    if not request.is_json:
        return jsonify({
            "error": "Missing JSON in request"
        }), 415

    response, status_code = register_user(request.get_json(silent=True))

    return jsonify(response), status_code

@auth_bp.route('/login', methods=['POST'])
def login():

    if not request.is_json:
        return jsonify({
            "error": "Missing JSON in request"
    }), 415

    response, status_code = authenticate_user(request.get_json(silent=True))

    return jsonify(response), status_code

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"msg": "Logged out successfully"}), 200

@auth_bp.route('/refresh_token', methods=["POST"])
@jwt_required(refresh=True)
def refresh_token():
    current_user = int(get_jwt_identity())
    response, status_code = refresh_user_token(current_user)
    return jsonify(response), status_code