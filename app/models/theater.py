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
    