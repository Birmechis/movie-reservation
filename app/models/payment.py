from datetime import datetime, timezone
from app.extension import db


class Payments(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    reservation_id = db.Column(
        db.Integer,
        db.ForeignKey("reservations.id"),
        nullable=False
    )

    amount = db.Column(db.Numeric(10, 2), nullable=False)

    currency = db.Column(
        db.String(10),
        nullable=False,
        default="ETB"
    )

    payment_method = db.Column(db.String(50), nullable=False)

    tx_ref = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    transaction_id = db.Column(
        db.String(255),
        unique=True,
        nullable=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="PENDING"
    )

    paid_at = db.Column(db.DateTime, nullable=True)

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

    reservation = db.relationship(
        "Reservations",
        back_populates="payments"
    )

    refunds = db.relationship(
        "Refunds",
        back_populates="payment",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "reservation_id": self.reservation_id,
            "amount": float(self.amount),
            "currency": self.currency,
            "payment_method": self.payment_method,
            "tx_ref": self.tx_ref,
            "transaction_id": self.transaction_id,
            "status": self.status,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Payment {self.id} - {self.status}>"


class Refunds(db.Model):
    __tablename__ = "refunds"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    payment_id = db.Column(db.Integer, db.ForeignKey("payments.id"), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    reason = db.Column(db.String(255), nullable=True)
    refund_transaction_id = db.Column(db.String(255), unique=True, nullable=True)
    status = db.Column(db.String(30), nullable=False, default="PENDING")
    refunded_at = db.Column(db.DateTime, nullable=True)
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

    payment = db.relationship("Payments", back_populates="refunds")

    def to_dict(self):
        return {
            "id": self.id,
            "payment_id": self.payment_id,
            "amount": float(self.amount),
            "reason": self.reason,
            "refund_transaction_id": self.refund_transaction_id,
            "status": self.status,
            "refunded_at": self.refunded_at.isoformat() if self.refunded_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<Refund {self.id} - {self.status}>"
