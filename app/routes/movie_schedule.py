from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, jwt_required
from app.models import Users
from app.services.movie_schedule_service import (
    add_movie_schedule,
    all_schedules,
    get_schedules_by_id,
    edit_schedules,
    remove_schedule,
    add_showtimes,
    all_showtimes,
    get_showtime_by_id,
    edit_showtime,
    remove_showtime,
    showtime_for_movie,
    showtime_for_screen,
    get_seats_of_showtime,
    get_avaiable_seat,
)

movie_schedule_bp = Blueprint("movie_schedule_bp", __name__)


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = int(get_jwt_identity())

        user = Users.query.get(user_id)

        if not user or user.role != "ADMIN":
            return jsonify({"msg": "Admin access required"}), 403

        return fn(*args, **kwargs)

    return wrapper


@movie_schedule_bp.route("/schedules", methods=["POST"])
@admin_required
def create_schedule():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    admin_id = int(get_jwt_identity())
    result, error = add_movie_schedule(data, admin_id)

    if error:
        if error.get("error") == "Validation failed":
            return jsonify(error), 400
        elif error.get("error") in ["Movie not found", "Screen not found"]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 201


@movie_schedule_bp.route("/schedules", methods=["GET"])
@jwt_required()
def get_all_schedules():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    if page < 1 or limit < 1:
        return jsonify({"error": "Page and limit must be positive integers"}), 400

    result, error = all_schedules(page, limit)

    if error:
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/schedules/<int:schedule_id>", methods=["GET"])
@jwt_required()
def get_schedule(schedule_id):
    result, error = get_schedules_by_id(schedule_id)

    if error:
        if error.get("error") == "Movie schedule not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/schedules/<int:schedule_id>", methods=["PUT", "PATCH"])
@admin_required
def update_schedule(schedule_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    admin_id = int(get_jwt_identity())
    result, error = edit_schedules(data, admin_id, schedule_id)

    if error:
        if error.get("error") == "Validation failed":
            return jsonify(error), 400
        elif error.get("error") in [
            "Schedule not found",
            "Movie not found",
            "Screen not found",
        ]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/schedules/<int:schedule_id>", methods=["DELETE"])
@admin_required
def delete_schedule(schedule_id):
    admin_id = int(get_jwt_identity())
    response = remove_schedule(admin_id, schedule_id)

    if isinstance(response, dict):
        return jsonify(response), 500

    result, error = response

    if error:
        if error.get("error") in [
            "Schedule not found",
            "Movie not found",
            "Screen not found",
        ]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/showtimes", methods=["POST"])
@admin_required
def create_showtime():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    admin_id = int(get_jwt_identity())
    result, error = add_showtimes(data, admin_id)

    if error:
        if error.get("error") == "Validation failed":
            return jsonify(error), 400
        elif error.get("error") in ["Movie not found", "Screen not found"]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 201


@movie_schedule_bp.route("/showtimes", methods=["GET"])
@jwt_required()
def get_all_showtimes():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)

    if page < 1 or limit < 1:
        return jsonify({"error": "Page and limit must be positive integers"}), 400

    result, error = all_showtimes(page, limit)

    if error:
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/showtimes/<int:show_id>", methods=["GET"])
@jwt_required()
def get_showtime(show_id):
    result, error = get_showtime_by_id(show_id)

    if error:
        if error.get("error") == "Showtime not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/showtimes/<int:show_id>", methods=["PUT", "PATCH"])
@admin_required
def update_showtime(show_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    admin_id = int(get_jwt_identity())
    result, error = edit_showtime(data, admin_id, show_id)

    if error:
        if error.get("error") == "Validation failed":
            return jsonify(error), 400
        elif error.get("error") in [
            "Showtime not found",
            "Movie not found",
            "Screen not found",
        ]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/showtimes/<int:show_id>", methods=["DELETE"])
@admin_required
def delete_showtime(show_id):
    admin_id = int(get_jwt_identity())
    result, error = remove_showtime(admin_id, show_id)

    if error:
        if error.get("error") in [
            "Showtime not found",
            "Movie not found",
            "Screen not found",
        ]:
            return jsonify(error), 404
        elif error.get("error") == "Forbidden":
            return jsonify(error), 403
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/movies/<int:movie_id>/showtimes", methods=["GET"])
@jwt_required()
def get_showtimes_by_movie(movie_id):
    result, error = showtime_for_movie(movie_id)

    if error:
        if error.get("error") == "Movie not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200


@movie_schedule_bp.route("/screens/<int:screen_id>/showtimes", methods=["GET"])
@jwt_required()
def get_showtimes_by_screen(screen_id):
    result, error = showtime_for_screen(screen_id)

    if error:
        if error.get("error") == "Screen not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200

@movie_schedule_bp.route('/showtime/<int:showtime_id>/seats')
@jwt_required()
def get_showtime_seat(showtime_id):
    result, error = get_seats_of_showtime(showtime_id)

    if error:
        if error.get("error") == "Seat not found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200

@movie_schedule_bp.route('/showtime/<int:showtime_id>/seats/available')
@jwt_required()
def get_available_showtime_seats(showtime_id):
    result, error = get_avaiable_seat(showtime_id)

    if error:
        if error.get("error") == "No avaiable seats found":
            return jsonify(error), 404
        return jsonify(error), 500

    return jsonify(result), 200