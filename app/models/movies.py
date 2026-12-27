from datetime import datetime, timezone
from app.extension import db


class Movies(db.Model):

    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tmdb_id = db.Column(db.Integer, unique=True, nullable=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    release_date = db.Column(db.Date, nullable=False)
    language = db.Column(db.String(120), nullable=False)
    poster_url = db.Column(db.String(255))
    trailer_url = db.Column(db.String(255))
    status = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    creator = db.relationship(
        "Users",
        back_populates="movies"
    )

    movie_genres = db.relationship(
        "MovieGenres",
        back_populates="movies",
        cascade="all, delete-orphan"
    )

    movie_actors = db.relationship(
        "MovieActors",
        back_populates = "movies", 
        cascade="all, delete-orphan"
    )

    schedules = db.relationship(
        "MovieSchedules",
        back_populates='movie',
        cascade="all, delete-orphan"
    )
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "description": self.description,
            "duration_minutes": self.duration_minutes,
            "release_date": self.release_date.isoformat() if self.release_date else None,
            "language": self.language,
            "poster_url": self.poster_url,
            "trailer_url": self.trailer_url,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def __repr__(self):
        return f"<Movie {self.title}>"


class Genres(db.Model):

    __tablename__ = "genres"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)

    movie_genres = db.relationship(
        "MovieGenres",
        back_populates="genre", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }

    def __repr__(self):
        return f"<genre: {self.name}>"

class MovieGenres(db.Model):

    __tablename__ = "movie_genre"

    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id', ondelete="CASCADE"), primary_key=True)
    genre_id = db.Column(db.Integer, db.ForeignKey('genres.id', ondelete="CASCADE"), primary_key=True)

    movies = db.relationship(
        "Movies",
        back_populates="movie_genres"
    )

    genre = db.relationship(
        "Genres",
        back_populates="movie_genres"
    )

    def to_dict(self):
        return {
            "movie_id": self.movie_id,
            "genre_id": self.genre_id,
            "genre_name": self.genre.name if self.genre else None
        }

class Actors(db.Model):

    __tablename__ = "actors"

    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, unique=True, nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    biography = db.Column(db.Text)
    photo_url = db.Column(db.String(255))

    movie_actors = db.relationship(
        "MovieActors",
         back_populates = "actors", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "tmdb_id": self.tmdb_id,
            "full_name": self.full_name,
            "biography": self.biography,
            "photo_url": self.photo_url
        }

    def __repr__(self):
        return f"<Actors: {self.full_name}>"

class MovieActors(db.Model):

    __tablename__ = "movie_actors"

    movie_id = db.Column(db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey("actors.id", ondelete="CASCADE"), primary_key=True)

    movies = db.relationship(
        "Movies",
        back_populates = "movie_actors"
    )

    actors = db.relationship(
        "Actors",
        back_populates = "movie_actors"
    )

    def to_dict(self):
        return {
            "movie_id": self.movie_id,
            "actor_id": self.actor_id
        }