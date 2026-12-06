from datetime import datetime
from typing import cast
from flask import jsonify
from app.extension import db
from app.models import Users, Movies, Genres, MovieGenres, Actors, MovieActors
from app.services.tmdb_service import fetch_movie_data, search_tmdb_movies


def search_external_movies(query):

    if not query:
        return []

    return search_tmdb_movies(query)


def get_all_movies(page, limit):

    calculate_offset = (page - 1) * limit
    total = Movies.query.count()
    records = Movies.query.offset(calculate_offset).limit(limit).all()

    return {
        "movies": [mv.to_dict() for mv in records],
        "page": page,
        "limit": limit,
        "total": total
    }

def get_movies_by_id(movie_id):

    movie = Movies.query.filter_by(id=movie_id).first()

    if not movie:
        return None, jsonify({"error": "Movie not found"}), 404

    return movie.to_dict()

def search_movies(title, page, limit):

    query = Movies.query

    if title:
        query = query.filter(Movies.title.ilike(f"%{title}%"))

    offset = (page - 1) * limit
    total = query.count()
    records = query.offset(offset).limit(limit).all()

    return {
        "movies": [mv.to_dict() for mv in records],
        "page": page,
        "limit": limit,
        "total": total
    }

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
        "movies": [mv.to_dict() for mv in records],
        "page": page,
        "limit": limit,
        "total": total
    }

def get_movies_by_actor(actor_name, page, limit):

    query = Movies.query

    if actor_name:
        actor = Actors.query.filter(Actors.full_name.ilike(f"%{actor_name}%")).first()

        if actor:
            query = query.join(MovieActors).filter(MovieActors.actor_id==actor.id)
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
        "movies": [mv.to_dict() for mv in records],
        "page": page,
        "limit": limit,
        "total": total
    }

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

    return new_movie.to_dict(), None


def backfill_movie_actors():
    # Get all existing movies that came from TMDB
    movies = Movies.query.filter(
        Movies.tmdb_id.isnot(None)
    ).all()

    total_actors_saved = 0
    total_relationships_saved = 0
    failed_movies = []

    for movie in movies:
        try:
            # Fetch the movie details and its cast from TMDB
            tmdb_data = fetch_movie_data(
                f"movie/{movie.tmdb_id}",
                params={"append_to_response": "credits"}
            )

            cast = tmdb_data.get("credits", {}).get("cast", [])

            if not cast:
                print(f"No cast found for: {movie.title}")
                continue

            for actor_data in cast[:20]:
                tmdb_actor_id = actor_data.get("id")

                if not tmdb_actor_id:
                    continue

                # Check whether this actor already exists
                actor = Actors.query.filter_by(
                    tmdb_id=tmdb_actor_id
                ).first()

                if not actor:
                    actor = Actors(
                        tmdb_id=tmdb_actor_id,
                        full_name=actor_data["name"],
                        photo_url=(
                            f"https://image.tmdb.org/t/p/w500"
                            f"{actor_data.get('profile_path')}"
                            if actor_data.get("profile_path")
                            else None
                        )
                    )

                    db.session.add(actor)
                    db.session.flush()

                    total_actors_saved += 1

                # Check whether this movie-actor relationship exists
                existing_relationship = MovieActors.query.filter_by(
                    movie_id=movie.id,
                    actor_id=actor.id
                ).first()

                if not existing_relationship:
                    movie_actor = MovieActors(
                        movie_id=movie.id,
                        actor_id=actor.id
                    )

                    db.session.add(movie_actor)
                    total_relationships_saved += 1

            # Save changes for this movie
            db.session.commit()

            print(f"Actors processed successfully: {movie.title}")

        except Exception as e:
            db.session.rollback()
            failed_movies.append(movie.title)
            print(f"Failed to process {movie.title}: {e}")

    return {
        "movies_processed": len(movies),
        "new_actors_saved": total_actors_saved,
        "new_relationships_saved": total_relationships_saved,
        "failed_movies": failed_movies
    }
