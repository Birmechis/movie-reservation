from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.reservation_service import (
    add_reservation,
    get_reservations,
    get_reservation_by_id,
    edit_reservation,
)

reservation_bp = Blueprint("reservation_bp", __name__)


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
