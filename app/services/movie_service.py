from datetime import datetime
from flask import jsonify, request
from app.extension import db
from app.models.movies import Movies, Genres, MovieGenres, Actors, MovieActors
from app.services.tmdb_service import fetch_movie_data, search_tmdb_movies
from app.schemas.movie_schema import MovieSchema, GenreSchema, ActorSchema, serialize
from marshmallow import ValidationError


def search_external_movies(query):

    if not query:
        return []

    return search_tmdb_movies(query)


def get_all_movies(page, limit):

    calculate_offset = (page - 1) * limit
    total = Movies.query.count()
    records = Movies.query.offset(calculate_offset).limit(limit).all()

    return {
        "movies": serialize(records, MovieSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def get_movies_by_id(movie_id):

    movie = Movies.query.filter_by(id=movie_id).first()

    if not movie:
        return None, jsonify({"error": "Movie not found"}), 404

    return serialize(movie, MovieSchema)

def search_movies(title, page, limit):

    query = Movies.query

    if title:
        query = query.filter(Movies.title.ilike(f"%{title}%"))

    offset = (page - 1) * limit
    total = query.count()
    records = query.offset(offset).limit(limit).all()

    return {
        "movies": serialize(records, MovieSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def get_movies_by_genre(genre_name, page, limit):
        
    query = Movies.query

    if genre_name:
        genre = Genres.query.filter(Genres.name.ilike(f"%{genre_name}%")).first()
        if genre:
            query = query.join(MovieGenres).filter(MovieGenres.genre_id==genre.id)
        else:
            return {
                "movies": [],
                "page": page,
                "limit": limit,
                "total": 0
            }

 
    offset = (page - 1) * limit
    total = query.count()
    records = query.offset(offset).limit(limit).all()

    return {
        "movies": serialize(records, MovieSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def get_movies_by_actor(actor_name, page, limit):

    query = Movies.query

    if actor_name:
        actor = Actors.query.filter(Actors.full_name.ilike(f"%{actor_name}%")).first()

        if actor:
            query = query.join(MovieActors).filter(MovieActors.actor_id==actor.id)
        else:
            return None, {
                "movies": [],
                "page": page,
                "limit": limit,
                "total": 0
            }
        
    offset = (page - 1) * limit
    total = query.count()
    records = query.offset(offset).limit(limit).all()

    return {
        "movies": serialize(records, MovieSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def create_movie(tmdb_id, admin_id):

    existing_movie = Movies.query.filter_by(tmdb_id=tmdb_id).first()

    if existing_movie:
        return None, "Movie already exists."

    tmdb_data = fetch_movie_data(
        f"movie/{tmdb_id}",
        params={"append_to_response": "credits"}
    )

    print("TMDB response keys:", tmdb_data.keys())

    credits = tmdb_data.get("credits", {})
    cast = credits.get("cast", [])

    print("Credits received:", bool(credits))
    print("Number of actors received:", len(cast))
    print("First 5 actors:", cast[:5])

    if not tmdb_data:
        return None, "Movie not found in TMDB."

    release_date = None

    if tmdb_data.get('release_date'):
        release_date = datetime.strptime(tmdb_data['release_date'], "%Y-%m-%d").date()

    trailer_url = None

    videos = tmdb_data.get('videos', {}).get('results', [])

    for video in videos:
        if (
            video.get('site') == 'YouTube' and
            video.get('type') == 'Trailer' and
            video.get('official') is True
        ):
            trailer_url = (f"https://www.youtube.com/watch?v={video.get('key')}")
            break

    new_movie = Movies(
        user_id=admin_id,
        tmdb_id=tmdb_id,
        title=tmdb_data.get('title'),
        description=tmdb_data.get('overview'),
        duration_minutes=tmdb_data.get('runtime'),
        release_date=release_date,
        language=tmdb_data.get('original_language'),
        poster_url=(
            f"https://image.tmdb.org/t/p/w500{tmdb_data.get('poster_path')}"
            f"{tmdb_data.get('poster_path')}"                   
            if tmdb_data.get('poster_path') else None
        ),
        trailer_url=trailer_url,
        status=('UPCOMING' if release_date and release_date > datetime.now().date() else 'RELEASED')
    )

    db.session.add(new_movie)
    db.session.flush()

    for genre_data in tmdb_data.get('genres', []):
        genre = Genres.query.filter(
            Genres.name.ilike(genre_data['name'])
        ).first()

        if not genre:
            genre = Genres(
                name=genre_data['name']
            )

            db.session.add(genre)
            db.session.flush()

        movie_genre = MovieGenres(
            movie_id=new_movie.id,
            genre_id=genre.id
        )

        db.session.add(movie_genre)

    for actor_data in tmdb_data.get("credits", {}).get("cast", []):
        actor = Actors.query.filter_by(
            tmdb_id=actor_data['id']
        ).first()

        if not actor:
            actor = Actors(
                tmdb_id=actor_data['id'],
                full_name=actor_data['name'],
                photo_url=(
                    f"https://image.tmdb.org/t/p/w500{actor_data.get('profile_path')}"
                    if actor_data.get("profile_path") else None
                )
            )
                
            db.session.add(actor)
            db.session.flush()

        movie_actor = MovieActors(
            movie_id=new_movie.id,
            actor_id=actor.id
        )

        db.session.add(movie_actor)

    db.session.commit()

    return serialize(new_movie, MovieSchema), None


def update_movie_status(admin_id, tmdb_id ):

    data = request.get_json()

    movie = Movies.query.filter_by(tmdb_id=tmdb_id).first()

    if not movie:
        return None, "Movie not found"

    if movie.user_id != admin_id:
        return None, "Forbidden"

    schema = MovieSchema(only=("status",))

    try:
        validated_data = schema.load(data)
    except ValidationError as err:
        return None, {
            "error": "Validation failed",
            "messages": err.messages
        }

    if "status" not in validated_data:
        return None, {
            "error": "Validation failed",
            "messages": {"status": ["Missing data for required field."]}
        }

    movie.status = validated_data["status"]

    db.session.commit()

    return serialize(movie, MovieSchema), None
    
def delete_movies(admin_id, tmdb_id):

    movie = Movies.query.filter_by(tmdb_id=tmdb_id).first()

    if not movie:
        return None, "Movie not found"

    if movie.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(movie)
    db.session.commit()

    return serialize(movie, MovieSchema), None

def all_genres(page, limit):

    calculate_offset = (page - 1) * limit
    total = Genres.query.count()
    records = Genres.query.offset(calculate_offset).limit(limit).all()

    return {
        "genre": serialize(records, GenreSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def genre_by_id(genre_id):
    
    genres = Genres.query.filter_by(id=genre_id).first()

    if not genres:
        return None, "Genre not found"

    return serialize(genres, GenreSchema), None

def all_actors(page, limit):

    calculate_offset = (page-1) * limit
    total = Actors.query.count()
    records = Actors.query.offset(calculate_offset).limit(limit).all()

    return {
        "actor": serialize(records, ActorSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def actor_by_id(actor_id):

    actors = Actors.query.filter_by(id=actor_id).first()

    if not actors:
        return None, "Actor not found"

    return serialize(actors, ActorSchema), None
