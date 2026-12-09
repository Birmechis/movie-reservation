from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.models import Users
from app.services.genre_actors import all_actors, all_genres, genre_by_id, actor_by_id

genact_bp = Blueprint('genre_actor', __name__)


@genact_bp.route('/genre', methods=['GET'])
@jwt_required()
def get_genres():

    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    result = all_genres(page, limit)

    return jsonify(result), 200

@genact_bp.route('/genre/<int:genre_id>', methods=['GET'])
@jwt_required()
def get_genre_by_id(genre_id):

    result = genre_by_id(genre_id)

    return jsonify(result), 200

@genact_bp.route('/actor', methods=['GET'])
@jwt_required()
def get_actors():

    page = max(1, request.args.get('page', 1, type=int))
    limit= max(1, min(request.args.get('limit', 1, type=int), 50))

    result = all_actors(page, limit)

    return jsonify(result), 200

@genact_bp.route('/actors/actor_id', methods=['GET'])
@jwt_required()
def get_actor_by_id(actor_id):

    result = actor_by_id(actor_id)

    return jsonify(result), 200