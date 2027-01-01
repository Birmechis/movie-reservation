import secrets
import string
from decimal import Decimal
from datetime import datetime, timezone, timedelta

from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError

from app.extension import db
from app.models import Reservations, ShowtimeSeats, Showtimes, Tickets
from app.schemas import ReservationSchema, TicketSchema, serialize


SEAT_PRICE_MULTIPLIERS = {
    "STANDARD": Decimal("1.00"),
    "PREMIUM": Decimal("1.25"),
    "VIP": Decimal("1.50"),
    "RECLINER": Decimal("1.75"),
}


def calculate_seat_price(showtime, seat):
    multiplier = SEAT_PRICE_MULTIPLIERS.get(
        seat.seat_type,
        Decimal("1.00")
    )

    return (
        showtime.ticket_price * multiplier
    ).quantize(Decimal("0.01"))


def generate_code():
    characters = string.ascii_uppercase + string.digits

    return f"RES-{''.join(secrets.choice(characters) for _ in range(8))}"


def add_reservation(user_id, showtimeseat_id):

    try:
    
        result = db.session.execute(
            update(ShowtimeSeats)
            .where(
                ShowtimeSeats.id == showtimeseat_id,
                ShowtimeSeats.status == "AVAILABLE"
            )
            .values(status="HELD")
        )

        if result.rowcount != 1:
            db.session.rollback()
            return None, {"error": "Seat is not available"}

        showtime_seat = ShowtimeSeats.query.get(showtimeseat_id)

        if showtime_seat.showtime.status != "SCHEDULED":
            db.session.rollback()
            return None, {"error": "Showtime is not available for booking"}

        total_amount = calculate_seat_price(
            showtime_seat.showtime,
            showtime_seat.seat
        )

        now = datetime.now(timezone.utc)
        expiration_time = now + timedelta(minutes=10)

        reservation_code = generate_code()
        while Reservations.query.filter_by(reservation_code=reservation_code).first():
            reservation_code = generate_code()

        new_reservation = Reservations(
            user_id=user_id,
            showtime_id=showtime_seat.showtime_id,
            reservation_code=reservation_code,
            total_amount=total_amount,
            status="PENDING",
            reserved_at=now,
            expires_at=expiration_time
        )

        db.session.add(new_reservation)
        db.session.commit()

        return serialize(new_reservation, ReservationSchema), None

    except SQLAlchemyError:
        db.session.rollback()

        return None, {
            "error": "Failed to create reservation"
        }


def get_reservations(page, limit):

    calculate_offset = (page - 1) * limit
    total = Reservations.query.count()
    records = Reservations.query.offset(calculate_offset).limit(limit).all()

    return {
        "reservations": serialize(records, ReservationSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }, None

def get_reservation_by_id(reservation_id):

    reservation = Reservations.query.get(reservation_id)

    if not reservation:
        return None, {"error": "Reservation not found"}

    return serialize(reservation, ReservationSchema), None

def edit_reservation(reservation_id, user_id, showtime_id, seat_ids):

    reservation = Reservations.query.get(reservation_id)

    if not reservation:
        return None, {"error": "Reservation not found"}

    if reservation.user_id != user_id:
        return None, {"error": "Forbidden"}

    if reservation.status != "PENDING":
        return None, {"error": "Only pending reservations can be updated"}

    showtime = Showtimes.query.get(showtime_id)

    if not showtime:
        return None, {"error": "Showtime not found"}

    if showtime.status != "SCHEDULED":
        return None, {"error": "Showtime is not active"}

    if not seat_ids or not isinstance(seat_ids, list):
        return None, {'error': 'seat_ids must be a non_empty list'}

    uq_seat_ids = list(set(seat_ids))

    new_showtime_seats = ShowtimeSeats.query.filter(
        ShowtimeSeats.showtime_id == showtime.id,
        ShowtimeSeats.seat_id.in_(uq_seat_ids)
    ).all()

    if len(new_showtime_seats) != len(uq_seat_ids):
        return None, {"error": "One or more seats were not found for this showtime"}

    unavailable = [s.seat_id for s in new_showtime_seats if s.status != "AVAILABLE"]

    if unavailable:
        return None, {"error": f"Seats not available: {unavailable}"}

    try:
        for seat in new_showtime_seats:
            seat.status = "HELD"

        reservation.showtime_id = showtime.id
        reservation.total_amount = showtime.ticket_price * len(new_showtime_seats)

        db.session.commit()

        return serialize(reservation, ReservationSchema), None

    except SQLAlchemyError:
        db.session.rollback()
        return None, {"error": "Failed to update reservation"}

def cancel_reservation(reservation_id, user_id):

    reservation = Reservations.query.get(reservation_id)

    if not reservation:
        return None, {"error": "Reservation not found"}

    if reservation.user_id != user_id:
        return None, {"error": "Forbidden"}

    if reservation.status != "PENDING":
        return None, {"error": "Only pending reservations can be cancelled"}

    try:
        reservation_seats = ShowtimeSeats.query.filter_by(
            showtime_id=reservation.showtime_id,
            reservation_id=reservation.id
        ).all()

        for seat in reservation_seats:
            seat.status = "AVAILABLE"
            seat.reservation_id = None

        reservation.status = "CANCELLED"

        db.session.commit()

        return serialize(reservation, ReservationSchema), None

    except SQLAlchemyError:
        db.session.rollback()
        return None, {"error": "Failed to cancel reservation"}

def get_ticket_details(ticket_id):

    ticket = Tickets.query.get(ticket_id)

    if not ticket:
        return None, {"error": "Ticket not found"}

    return serialize(ticket, TicketSchema), None

def get_tickets_for_reservation(reservation_id):

    tickets = Tickets.query.filter_by(reservation_id=reservation_id).all()

    if not tickets:
        return None, {"error": "No tickets found for this reservation"}

    return serialize(tickets, TicketSchema, many=True), None

def validate_ticket(ticket_id, admin_id):

    ticket = Tickets.query.get(ticket_id)

    if not ticket:
        return None, {"error": "Ticket not found"}

    if ticket.status != "ACTIVE":
        return None, {"error": "Ticket is not active and cannot be validated"}

    reservation = Reservations.query.get(ticket.reservation_id)

    if not reservation:
        return None, {"error": "Associated reservation not found"}

    if reservation.status != "CONFIRMED":
        return None, {"error": "Associated reservation is not confirmed"}

    showtime = Showtimes.query.get(reservation.showtime_id)

    if not showtime:
        return None, {"error": "Associated showtime not found"}

    try:
        result = db.execute(
            update(Tickets)
            .where(
                Tickets.id == ticket_id,
                Tickets.status == "ACTIVE"
            )
            .values(
                status="USED",
                used_at=datetime.now(timezone.utc)
            )
        )

        if result.rowcount == 0:
            db.session.rollback()
            return None, {"error": "Ticket has already been validated"}

        db.session.commit()
        db.session.refresh(ticket)

        return serialize(ticket, TicketSchema), None
    except SQLAlchemyError:
        db.session.rollback()
        return None, {"error": "Failed to validate ticket"}