from functools import wraps
from app.models.users import Users
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, verify_jwt_in_request, get_jwt_identity
from app.services.theater_service import(
    all_theater, 
    theater_by_id, 
    theater_creation, 
    theater_deletion, 
    theater_edit,
    screens_in_theater,
    all_screens,
    add_screens,
    edit_screens,
    delete_screen,
    add_seats,
    seat_in_screens,
    all_seats,
    edit_seats,
    remove_seat,
)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = int(get_jwt_identity())

        user = Users.query.get(user_id)

        if not user or user.role != "ADMIN":
            return jsonify({
                "msg": "Admin access required"
            }), 403

        return fn(*args, **kwargs)

    return wrapper


theater_bp = Blueprint('theater', __name__)

@theater_bp.route('/theater', methods=['GET'])
@jwt_required()
def get_theater():

    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    result = all_theater(page, limit)

    return jsonify(result), 200

@theater_bp.route('/theater/<int:theater_id>', methods=['GET'])
@jwt_required()
def get_theater_by_id(theater_id):

    result = theater_by_id(theater_id)

    return jsonify(result), 200

@theater_bp.route('/theater', methods=['POST'])
@admin_required
def create_theater():

    data = request.get_json(silent=True)
    admin_id = int(get_jwt_identity())

    result, error = theater_creation(data, admin_id)

    if error:
        status_code = 409 if error=="Theaters already exists" else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "Theater created successfully",
        "theaters": result
    }), 201

@theater_bp.route('/theater/<int:theater_id>', methods=['PUT'])
@admin_required
def update_theater(theater_id):

    data = request.get_json(silent=True)
    admin_id = int(get_jwt_identity())

    result, error = theater_edit(data, theater_id, admin_id)

    if error:
        status_code = 403 if error=="Forbidden" else 404 if error in ["theater not found"] else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "Update successfull",
        "theaters": result
    }), 200

@theater_bp.route('/theater/<int:theater_id>', methods=["DELETE"])
@admin_required
def delete_theater(theater_id):

    admin_id = int(get_jwt_identity())

    result, error = theater_deletion(admin_id, theater_id)

    if error:
        status_code = 403 if error == "Forbidden" else 404

        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "Deleted successfully",
        "movie": result
    }),200

@theater_bp.route('/theater/<int:theater_id>/screens', methods=['GET'])
@jwt_required()
def get_screens_in_theater(theater_id):

    result, error = screens_in_theater(theater_id)

    if error:
          status_code = 404 if error == "Theater not found" else 400
          return jsonify({"error": error}), status_code

    return jsonify({
        "screens in theater": result
    }), 200

@theater_bp.route('/screens', methods=["GET"])
@jwt_required()
def get_all_screens():

    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    result = all_screens(page, limit)

    return jsonify(result), 200

@theater_bp.route('/theater/<int:theater_id>/screens', methods=['POST'])
@admin_required
def create_screen(theater_id):

    data = request.get_json(silent=True)
    admin_id = int(get_jwt_identity())

    result, error = add_screens(data, admin_id, theater_id)

    if error:
        status_code = 409 if error == "screans already exist" else 404 if error in ["Screen not found", "Theater not found"] else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "Screen created successfully",
        "screens": result
    }), 201

@theater_bp.route('/screens/<int:screen_id>', methods=['PUT'])
@admin_required
def update_screens(screen_id):

    data = request.get_json(silent=True)
    admin_id = int(get_jwt_identity())

    result, error = edit_screens(data, admin_id, screen_id)

    if error:
        status_code = 403 if error=="Forbidden" else 404 if error in ["Screen not found", "Theater not found"] else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "screen updated successfully",
        "screen": result
    }), 200

@theater_bp.route('/screens/<int:screen_id>', methods=['DELETE'])
@admin_required
def delete_screens(screen_id):

    admin_id = int(get_jwt_identity())

    result, error = delete_screen(admin_id, screen_id)

    if error:
        status_code = 403 if error=="Forbidden" else 404 if error in ["Screen not found", "Theater not found"] else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "screen deleted successfully",
        "screen": result
    }), 200

@theater_bp.route("/screens/<int:screen_id>/seats", methods=["POST"])
@admin_required
def create_seat(screen_id):
    admin_id = get_jwt_identity()
    data = request.get_json(silent=True)

    result, error = add_seats(data, admin_id, screen_id)
  
    if error:
        status_code = 409 if error == "Seats already exist" else 404 if error in ["Screens not found"] else 400
        return jsonify({"error": error}), status_code

    return jsonify({
        "msg": "Seats created successfully",
        "seats": result
    }), 201

@theater_bp.route("/seats", methods=["GET"])
@jwt_required()
def get_all_seats():
    page = max(1, request.args.get("page", default=1, type=int))
    limit = max(1, min(request.args.get("limit", default=10, type=int), 50))

    result = all_seats(page, limit)
    return jsonify(result), 200

@theater_bp.route("/screens/<int:screen_id>/seats", methods=["GET"])
@jwt_required()
def get_seats_by_screen(screen_id):
    result, error = seat_in_screens(screen_id)
    if error:
        return jsonify({"error": error}), 404

    return jsonify(result), 200

@theater_bp.route("/seats/<int:seat_id>", methods=["PUT"])
@admin_required
def update_seat(seat_id):
    admin_id = int(get_jwt_identity())
    data = request.get_json(silent=True)

    result, error = edit_seats(data, admin_id, seat_id)
    if error:
        if error == "Forbidden":
            return jsonify({"error": error}), 403
        if "not found" in error.lower():
            return jsonify({"error": error}), 404
        return jsonify({"error": error}), 400

    return jsonify({
        "msg": "Seat updated successfully",
        "seat": result
    }), 200

@theater_bp.route("/seats/<int:seat_id>", methods=["DELETE"])
@admin_required
def delete_seat(seat_id):
    admin_id = get_jwt_identity()

    result, error = remove_seat(admin_id, seat_id)
    if error:
        if error == "Forbidden":
            return jsonify({"error": error}), 403
        return jsonify({"error": error}), 404

    return jsonify({
        "msg": "Seat deleted successfully",
        "seat": result
    }), 200