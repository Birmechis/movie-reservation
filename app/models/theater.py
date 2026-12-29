from app.extension import db
from datetime import datetime, timezone


class Theaters(db.Model):

    __tablename__ = "theaters"

    id = db.Column(db.Integer, primary_key=True)
    user_id=db.Column(db.Integer, db.ForeignKey('users.id'))
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(255),)
    city = db.Column(db.String(120))
    latitude = db.Column(db.Numeric(10, 8))
    longitude = db.Column(db.Numeric(11, 8))
    description = db.Column(db.Text)
    status = db.Column(db.String(80), default='ACTIVE')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
  
    screens = db.relationship(
        "Screens",
        backref="theater",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "city": self.city,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"Theaters: {self.name}"


class Screens(db.Model):

    __tablename__ = "screens"

    id=db.Column(db.Integer, primary_key=True)
    theater_id=db.Column(db.Integer, db.ForeignKey("theaters.id"), nullable=False)
    name=db.Column(db.String(120), nullable=False)
    screen_type=db.Column(db.String(80), nullable=False)
    total_seats=db.Column(db.Integer, nullable=False)
    status=db.Column(db.String(80), default="ACTIVE")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    schedules = db.relationship(
        "MovieSchedules",
        back_populates='screen',
        cascade='all, delete-orphan'
    )
    
    seats = db.relationship(
        "Seats",
        back_populates='screen',   
    )


    def to_dict(self):
        return {
            "id": self.id,
            "theater_id": self.theater_id,
            "name": self.name,
            "screen_type": self.screen_type,
            "total_seats": self.total_seats,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"Screens: {self.name}, {self.total_seats}"


class Seats(db.Model):
    __tablename__ = "seats"

    id = db.Column(db.Integer, primary_key=True)
    screen_id = db.Column(
        db.Integer,
        db.ForeignKey("screens.id"),
        nullable=False
    )
    row = db.Column(db.String(10), nullable=False)
    seat_number = db.Column(db.Integer, nullable=False)
    seat_type = db.Column(db.String(50), default="STANDARD")
    status = db.Column(db.String(50), default="ACTIVE")
    screen = db.relationship("Screens", back_populates="seats")

    __table_args__ = (
        db.UniqueConstraint(
            "screen_id",
            "row",
            "seat_number",
            name="uq_screen_row_seat"
        ),
    )

    showtime_seats = db.relationship(
        "ShowtimeSeats",
        back_populates="seat",
        cascade="all, delete-orphan"
    )

    tickets = db.relationship(
        "Tickets",
        back_populates="seat"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "screen_id": self.screen_id,
            "row": self.row,
            "seat_number": self.seat_number,
            "seat_type": self.seat_type,
            "status": self.status
        }

    def __repr__(self):
        return f"Seats: {self.row}, {self.seat_number}"