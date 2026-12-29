
from app.extension import db
from datetime import datetime, timezone


class MovieSchedules(db.Model):
    __tablename__ = "movie_schedules"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    movie_id = db.Column(
        db.Integer,
        db.ForeignKey("movies.id"),
        nullable=False
    )

    screen_id = db.Column(
        db.Integer,
        db.ForeignKey("screens.id"),
        nullable=False
    )

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)

    day_of_week = db.Column(db.JSON, nullable=False)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="ACTIVE"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    movie = db.relationship(
        "Movies",
        back_populates="schedules"
    )

    screen = db.relationship(
        "Screens",
        back_populates="schedules"
    )

    showtimes = db.relationship(
        "Showtimes",
        back_populates="schedule",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "movie_id": self.movie_id,
            "screen_id": self.screen_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "day_of_week": self.day_of_week,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class Showtimes(db.Model):
    __tablename__ = "showtimes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    schedule_id = db.Column(
        db.Integer,
        db.ForeignKey("movie_schedules.id"),
        nullable=True
    )

    movie_id = db.Column(
        db.Integer,
        db.ForeignKey("movies.id"),
        nullable=False
    )

    screen_id = db.Column(
        db.Integer,
        db.ForeignKey("screens.id"),
        nullable=False
    )

    show_date = db.Column(db.Date, nullable=False)

    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)

    ticket_price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="SCHEDULED"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    schedule = db.relationship(
        "MovieSchedules",
        back_populates="showtimes"
    )

    showtime_seats = db.relationship(
        "ShowtimeSeats",
        back_populates="showtime",
        cascade="all, delete-orphan"
    )

    reservations = db.relationship(
        "Reservations",
        back_populates="showtime"
    )

    movie = db.relationship("Movies")
    screen = db.relationship("Screens")

    def to_dict(self):
        return {
            "id": self.id,
            "schedule_id": self.schedule_id,
            "movie_id": self.movie_id,
            "screen_id": self.screen_id,
            "show_date": self.show_date.isoformat(),
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "ticket_price": float(self.ticket_price),
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

class ShowtimeSeats(db.Model):

    __tablename__ = "showtime_seats"

    id = db.Column(db.Integer, primary_key=True)
    showtime_id = db.Column(db.Integer, db.ForeignKey("showtimes.id", ondelete="CASCADE"), nullable=False)
    seat_id = db.Column(db.Integer, db.ForeignKey("seats.id", ondelete="CASCADE"), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="AVAILABLE") 

    __table_args__ = (
        db.UniqueConstraint("showtime_id", "seat_id", name="uq_showtime_seat"),
    )

    showtime = db.relationship("Showtimes", back_populates="showtime_seats")
    seat = db.relationship("Seats", back_populates="showtime_seats")    