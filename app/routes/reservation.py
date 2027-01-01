from functools import wraps
from app.models import Users
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from app.services.reservation_service import (
    add_reservation,
    cancel_reservation,
    get_reservations,
    get_reservation_by_id,
    edit_reservation,
    get_ticket_details,
    validate_ticket,
)

reservation_bp = Blueprint("reservation_bp", __name__)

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

@reservation_bp.route("/reservations", methods=["POST"])
@jwt_required()
def create_reservation():
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    showtimeseat_id = data.get("showtimeseat_id")

    if not showtimeseat_id:
        return jsonify({"error": "showtimeseat_id is required"}), 400

    result, error = add_reservation(user_id, showtimeseat_id)

    if error:
        if error.get("error") == "Seat is not available":
            return jsonify(error), 409
        if error.get("error") == "Showtime is not available for booking":
            return jsonify(error), 400
        return jsonify(error), 500

    return jsonify(result), 201


@reservation_bp.route("/reservations", methods=["GET"])
@jwt_required()
def list_reservations():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    result, error = get_reservations(page, limit)

    if error:
        return jsonify(error), 500

    return jsonify(result), 200


@reservation_bp.route("/reservations/<int:reservation_id>", methods=["GET"])
@jwt_required()
def get_reservation(reservation_id):
    result, error = get_reservation_by_id(reservation_id)

    if error:
        if error.get("error") == "Reservation not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200


@reservation_bp.route("/reservations/<int:reservation_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_reservation(reservation_id):
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    result, error = edit_reservation(
        reservation_id,
        user_id,
        data.get("showtime_id"),
        data.get("seat_ids")
    )

    if error:
        message = error.get("error", "")
        if message in ("Reservation not found", "Showtime not found"):
            return jsonify(error), 404
        if message == "Forbidden":
            return jsonify(error), 403
        if message in (
            "Only pending reservations can be updated",
            "Showtime is not active",
            "seat_ids must be a non_empty list",
            "One or more seats were not found for this showtime",
        ):
            return jsonify(error), 400
        if message.startswith("Seats not available"):
            return jsonify(error), 409
        return jsonify(error), 500

    return jsonify(result), 200

@reservation_bp.route('/reservations/<int:reservation_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_reservations(reservation_id):

    user_id = int(get_jwt_identity())

    result, error = cancel_reservation(reservation_id, user_id)

    if error:
        message = error.get("error", "")
        if message == "Reservation not found":
            return jsonify(error), 404
        if message == "Forbidden":
            return jsonify(error), 403
        if message == "Only pending reservations can be cancelled":
            return jsonify(error), 400
        return jsonify(error), 500

    return jsonify(result), 200

@reservation_bp.route("/tickets/<int:ticket_id>", methods=["GET"])
@jwt_required()
def get_ticket(ticket_id):

    result, error = get_ticket_details(ticket_id)

    if error:
        if error.get("error") == "Ticket not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200

@reservation_bp.route("/reservations/<int:reservation_id>/tickets", methods=["GET"])
@jwt_required()
def get_reservation_tickets(reservation_id):
    result, error = get_reservation_by_id(reservation_id)

    if error:
        if error.get("error") == "Reservation not found":
            return jsonify(error), 404
        return jsonify(error), 500

    tickets = result.get("tickets", [])
    return jsonify({"tickets": tickets}), 200

@reservation_bp.route('/tickets/<int:ticket_id>/validate', methods=['POST'])
@admin_required
def validate_tickets(ticket_id):

    admin_id = int(get_jwt_identity())

    result, error = validate_ticket(ticket_id, admin_id)

    if error:
        status_code = 404 if error.get("error") == "Ticket not found" else 400
        return jsonify(error), status_code

    return jsonify({
        "message": "Ticket validated successfully",
        "ticket": result
    }), 200