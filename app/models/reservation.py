from datetime import datetime, timezone
from app.extension import db


class Reservations(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    showtime_id = db.Column(db.Integer, db.ForeignKey("showtimes.id"), nullable=False)
    reservation_code = db.Column(db.String(50), unique=True, nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="PENDING")
    reserved_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    user = db.relationship("Users", back_populates="reservations")
    showtime = db.relationship("Showtimes", back_populates="reservations")
    tickets = db.relationship(
        "Tickets",
        back_populates="reservation",
        cascade="all, delete-orphan"
    )
    payments = db.relationship(
        "Payments",
        back_populates="reservation",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "showtime_id": self.showtime_id,
            "reservation_code": self.reservation_code,
            "total_amount": float(self.total_amount),
            "status": self.status,
            "reserved_at": self.reserved_at.isoformat() if self.reserved_at else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<Reservation {self.reservation_code}>"


class Tickets(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    reservation_id = db.Column(db.Integer, db.ForeignKey("reservations.id"), nullable=False)
    seat_id = db.Column(db.Integer, db.ForeignKey("seats.id"), nullable=False)
    showtime_id = db.Column(db.Integer, db.ForeignKey("showtimes.id"), nullable=False)
    ticket_code = db.Column(db.String(100), unique=True, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="ACTIVE")
    issued_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    reservation = db.relationship("Reservations", back_populates="tickets")
    seat = db.relationship("Seats", back_populates="tickets")

    __table_args__ = (
        db.UniqueConstraint("seat_id","showtime_id", name="uq_ticket_showtime_seat"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "reservation_id": self.reservation_id,
            "seat_id": self.seat_id,
            "ticket_code": self.ticket_code,
            "price": float(self.price),
            "status": self.status,
            "issued_at": self.issued_at.isoformat() if self.issued_at else None,
            "used_at": self.used_at.isoformat() if self.used_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<Ticket {self.ticket_code}>"
