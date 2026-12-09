from app.extension import db
from flask import request
from app.models import Genres, Actors

def all_genres(page, limit):

    calculate_offset = (page - 1) * limit
    total = Genres.query.count()
    records = Genres.query.offset(calculate_offset).limit(limit).all()

    return {
        "genre": [genre.to_dict() for genre in records],
        "page": page,
        "limit": limit,
        "total": total
    }

def genre_by_id(genre_id):
    
    genres = Genres.query.filter_by(id=genre_id).first()

    if not genres:
        return None, "Genre not found"

    return genres.to_dict()

def all_actors(page, limit):

    calculate_offset = (page-1) * limit
    total = Actors.query.count()
    records = Actors.query.offset(calculate_offset).limit(limit).all()

    return {
        "actor":[actor.to_dict() for actor in records],
        "page": page,
        "limit": limit,
        "total": total
    }

def actor_by_id(actor_id):

    actors = Actors.query.filter_by(id=actor_id).first()

    if not actors:
        return None, "Actor not found"

    return actors.to_dcit()
