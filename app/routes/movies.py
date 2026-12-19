from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required, verify_jwt_in_request
from app.models import Users
from app.services.movie_service import (
     get_all_movies,
     get_movies_by_id,
     search_movies,
     get_movies_by_genre,
     create_movie,
     get_movies_by_actor,
     search_external_movies,
     update_movie_status,
     delete_movies,
     all_genres,
     all_actors,
     genre_by_id,
     actor_by_id
)
from app.models import Movies

movie_bp = Blueprint('movie', __name__)

def admin_required(fn):
     @wraps(fn)
     def wrapper(*args, **kwargs):
          verify_jwt_in_request()
          user_id = get_jwt_identity()
          user = Users.query.get(user_id)

          if not user or user.role != "ADMIN":
               return jsonify({
                    "msg":  "Admin access required"
               }), 403
          return fn(*args, **kwargs)
     return wrapper

@movie_bp.route('/movies', methods=['GET'])
@jwt_required()
def get_movies():

    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    result = get_all_movies(page, limit)

    return jsonify(result), 200

@movie_bp.route('/movies/<int:movie_id>', methods=['GET'])
@jwt_required()
def get_movie_by_id(movie_id):

     result = get_movies_by_id(movie_id)

     return jsonify(result), 200

@movie_bp.route('/movies',methods=['GET'])
@jwt_required()
def search_movies():

     search = request.args.get("title", "").strip()

     page = max(1, request.args.get('page', 1, type=int))
     limit = max(1, min(request.args.get('limit', 10, type=int), 50))

     result = search_movies(search, page, limit)

     return jsonify(result), 200

@movie_bp.route('/movies/genre', methods=['GET'])
@jwt_required()
def get_movie_by_genre():

    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    genre = request.args.get('genre', '').strip()

    result = get_movies_by_genre(genre, page, limit)

    return jsonify(result), 200

@movie_bp.route('/movies/actor', methods=['GET'])
@jwt_required()
def get_movies_by_actors():

     page = max(1, request.args.get('page', type=int))
     limit = max(1, min(request.args.get('limit', 10, type=int), 50))

     actor = request.args.get('actor', '').strip()

     result = get_movies_by_actor(actor, page, limit)

     return jsonify(result), 200

@movie_bp.route('/movies/search-tmdb', methods=['GET'])
@admin_required
def search_tmdb_movies():

    query = request.args.get('query', '').strip()

    if not query:
        return jsonify({"error": "Movie title is required"}), 400

    result = search_external_movies(query)

    return jsonify(result), 200

@movie_bp.route('/movies/import/<int:tmdb_id>', methods=['POST'])
@admin_required
def create_movies(tmdb_id):

     admin_id = int(get_jwt_identity())

     result, error = create_movie(tmdb_id, admin_id)

     if error:
          status_code = 409 if error == "Movie already exists." else 404

          return jsonify({"error": error}), status_code

     return jsonify({
          "msg": "Movie created successfully",
          "movie": result
     }), 201

@movie_bp.route('/movies/update/<int:tmdb_id>', methods=['PUT'])
@admin_required
def update_movies_statuses(tmdb_id):

     admin_id = int(get_jwt_identity())

     result, error = update_movie_status(admin_id, tmdb_id)

     if error:
          status_code = 403 if error == "Forbidden" else 404

          return jsonify({"error": error}), status_code

     return jsonify({
          "msg": "Movie updated successfully",
          "movie": result
     }), 200

@movie_bp.route('/movies/delete/<int:tmdb_id>', methods=['DELETE'])
@admin_required
def delete_movie(tmdb_id):

     admin_id = int(get_jwt_identity())

     result, error = delete_movies(admin_id, tmdb_id)

     if error:
          status_code = 403 if error == "Forbidden" else 404

          return jsonify({"error": error}), status_code

     return jsonify({
          "msg": "Deleted successfully",
          "movie": result
     }),200

@movie_bp.route('/genre', methods=['GET'])
@jwt_required()
def get_genres():
    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 10, type=int), 50))

    result = all_genres(page, limit)

    return jsonify(result), 200


@movie_bp.route('/genre/<int:genre_id>', methods=['GET'])
@jwt_required()
def get_genre_by_id(genre_id):
    result = genre_by_id(genre_id)

    return jsonify(result), 200


@movie_bp.route('/actor', methods=['GET'])
@jwt_required()
def get_actors():
    page = max(1, request.args.get('page', 1, type=int))
    limit = max(1, min(request.args.get('limit', 1, type=int), 50))

    result = all_actors(page, limit)

    return jsonify(result), 200


@movie_bp.route('/actors/<int:actor_id>', methods=['GET'])
@jwt_required()
def get_actor_by_id(actor_id):
    result = actor_by_id(actor_id)

    return jsonify(result), 200