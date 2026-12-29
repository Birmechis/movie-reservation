from flask import request
from app.extension import db
from marshmallow import ValidationError
from app.models import MovieSchedules, Showtimes, Movies, Screens, Seats, ShowtimeSeats
from app.schemas.movie_schedules_schema import MovieScheduleSchema, ShowTimesSchema, ShowtimeSeatsSchema, serialize

def add_movie_schedule(data, admin_id):

    schema = MovieScheduleSchema()

    try:
        validate_data = schema.load(data)
    except ValidationError as e:
        return None, {
            "error": "Validation failed",
            "messages": e.messages
        }

    movie = Movies.query.get(validate_data['movie_id'])

    if not movie:
        return None, {
            "error": "Movie not found"
        }

    screen = Screens.query.get(validate_data['screen_id'])

    if not screen:
        return None, {
            "error": "Screen not found"
        }

    if screen.theater.user_id != admin_id:
        return None, {"error": "Forbidden"}

    new_schedules = MovieSchedules(
        movie_id=validate_data.get('movie_id'),
        screen_id=validate_data.get('screen_id'),
        start_date=validate_data.get('start_date'),
        end_date=validate_data.get('end_date'),
        day_of_week=validate_data.get('day_of_week'),
        status=validate_data.get('status')
    )

    try:
        db.session.add(new_schedules)
        db.session.commit()
        
        return serialize(new_schedules, MovieScheduleSchema, many=False), None

    except Exception:
        db.session.rollback()
        return None, {"error": "Failed to create movie schedule"}

def all_schedules(page, limit):

     calculate_offset = (page - 1) * limit
     total = MovieSchedules.query.count()
     records = MovieSchedules.query.offset(calculate_offset).limit(limit).all()

     return {
         "schedules": serialize(records, MovieScheduleSchema, many=True),
         "page": page,
         "limit": limit,
         "total": total
     }, None

def get_schedules_by_id(schedule_id):
    show = MovieSchedules.query.get(schedule_id)

    if not show:
        return None, {"error": "Movie schedule not found"}

    return serialize(show, MovieScheduleSchema, many=False), None


def edit_schedules(data, admin_id, schedule_id):

    schedules = MovieSchedules.query.get(schedule_id)

    if not schedules:
        return None, {
            "error": "Schedule not found"
        }

    if schedules.screen.theater.user_id != admin_id:
        return None, {"error": "Forbidden"}

    schema = MovieScheduleSchema()

    try:
        validate_data = schema.load(data, partial=True)
    except ValidationError as e:
        return None, {
            "error": "Validation failed",
            "messages": e.messages
        }

    if "movie_id" in validate_data:
        movie = Movies.query.get(validate_data['movie_id'])
        if not movie:
            return None, {"error": "Movie not found"}

    if "screen_id" in validate_data:
        screen = Screens.query.get(validate_data['screen_id'])
        if not screen:
            return None, {"error": "Screen not found"}
        if screen.theater.user_id != admin_id:
            return None, {"error": "Forbidden"}
    
    for key, value in validate_data.items():
        setattr(schedules, key, value)

    try:
        db.session.commit()
        return serialize(schedules, MovieScheduleSchema, many=False), None
    except Exception:
        db.session.rollback()
        return None, {"error": "Failed to update movie schedule"}

def remove_schedule(admin_id, schedule_id):

    schedules = MovieSchedules.query.get(schedule_id)

    if not schedules:
        return None, {
            "error": "Schedule not found"
        }

    if schedules.screen.theater.user_id != admin_id:
        return None, {"error": "Forbidden"}
        
    movie = Movies.query.get(schedules.movie_id)

    if not movie:
        return None, {
            "error": "Movie not found"
        }

    screen = Screens.query.get(schedules.screen_id)

    if not screen:
        return None, {
            "error": "Screen not found"
        }

    if screen.theater.user_id != admin_id:
        return None, {
            "error": "Forbidden"
        }

    try:
         delete_data = serialize(schedules, MovieScheduleSchema, many=False)
         db.session.delete(schedules)
         db.session.commit()
         return delete_data, None
    except Exception:
        db.session.rollback()
        return {"error": "Failed to delete movie schedule"}


#showtime services
def add_showtimes(data, admin_id):

    schema = ShowTimesSchema()

    try:
        validate_data = schema.load(data)
    except ValidationError as e:
        return None, {
            "error": "Validation failed",
            "messages": e.messages
        }

    movie = Movies.query.get(validate_data['movie_id'])

    if not movie:
        return None, {
            "error": "Movie not found"
        }

    screen = Screens.query.get(validate_data['screen_id'])

    if not screen:
        return None, {
            "error": "Screen not found"
        }

    if screen.theater.user_id != admin_id:
        return None, {"error": "Forbidden"}

    new_show = Showtimes(
        movie_id=validate_data.get('movie_id'),
        screen_id=validate_data.get('screen_id'),
        show_date=validate_data.get('show_date'),
        start_time=validate_data.get('start_time'),
        end_time=validate_data.get('end_time'),
        ticket_price=validate_data.get('ticket_price'),
        status=validate_data.get('status')
    )

    try:
        db.session.add(new_show)
        db.session.flush()

        active_seats = Seats.query.filter_by(
            screen_id=screen.id,
            status='ACTIVE'
        ).all()

        showtime_seats = [
            ShowtimeSeats(
                showtime_id=new_show.id,
                seat_id=seat.id,
                status="AVAILABLE"
            )
            for seat in active_seats
        ]

        if showtime_seats:
            db.session.add_all(showtime_seats)

        db.session.commit()

        return serialize(new_show, ShowTimesSchema, many=False), None
    
    except Exception:
        db.session.rollback()
        return None, {"error": "Failed to create Show time"}

def all_showtimes(page, limit):
    
    calculate_offset = (page - 1) * limit
    total = Showtimes.query.count()
    records = Showtimes.query.offset(calculate_offset).limit(limit).all()

    return {
         "showtimes": serialize(records, ShowTimesSchema, many=True),
         "page": page,
         "limit": limit,
         "total": total
     }, None

def get_showtime_by_id(show_id):
    show = Showtimes.query.get(show_id)

    if not show:
        return None, {"error": "Showtime not found"}

    return serialize(show, ShowTimesSchema, many=False), None


def edit_showtime(data, admin_id, show_id):

    shows = Showtimes.query.get(show_id)

    if not shows:
        return None, {
            "error":"Showtime not found"
        }
    
    if shows.screen.theater.user_id != admin_id:
        return None, {
            "error": "Forbidden"
        }

    schema = ShowTimesSchema()

    try:
        validate_data = schema.load(data, partial=True)
    except ValidationError as e:
        return None, {
            "error": "Validation failed",
            "messages": e.messages
        }

    if 'movie_id' in validate_data:
        movie = Movies.query.get(validate_data['movie_id'])

        if not movie:
            return None, {
            "error": "Movie not found"
            }

    if 'screen_id' in validate_data:
        screen = Screens.query.get(validate_data['screen_id'])

        if not screen:
            return None, {"error": "Screen not found"}
        if screen.theater.user_id != admin_id:
            return None, {"error": "Forbidden"}
        
    for key, value in validate_data.items():
        setattr(shows, key, value)

    try:
        db.session.commit()
        return serialize(shows, ShowTimesSchema, many=False), None
    except Exception:
        db.session.rollback()
        return None, {"error": "Failed to update showtime"}

def remove_showtime(admin_id, show_id):

    shows = Showtimes.query.get(show_id)

    if not shows:
        return None, {
            "error": "Showtime not found"
        }

    movie = Movies.query.get(shows.movie_id)

    if not movie:
        return None, {
            "error": "Movie not found"
        }

    screen = Screens.query.get(shows.screen_id)

    if not screen:
        return None, {
            "error": "Screen not found"
        }

    if screen.theater.user_id != admin_id:
        return None, {
            "error": "Forbidden"
        }

    try:
        delete_data = serialize(shows, ShowTimesSchema, many=False)
        db.session.delete(shows)
        db.session.commit()
        return delete_data, None
    except Exception:
        db.session.rollback()
        return None,  {"error": "Failed to delete showtime"}

def showtime_for_movie(movie_id):

    movie = Movies.query.get(movie_id)

    if not movie:
        return None, {"error": "Movie not found"}

    showtimes = Showtimes.query.filter_by(movie_id=movie_id).all()

    return serialize(showtimes, ShowTimesSchema, many=True), None

def showtime_for_screen(screen_id):

    screen = Screens.query.get(screen_id)

    if not screen:
        return None, {"error": "Screen not found"}

    showtimes = Showtimes.query.filter_by(screen_id=screen_id).all()

    return serialize(showtimes, ShowTimesSchema, many=True), None    

def get_seats_of_showtime(showtime_id):

    seats = ShowtimeSeats.query.filter_by(showtime_id=showtime_id).all()

    if not seats:
        return None, {"error": "Seat not found for this showtime"}

    return serialize(seats, ShowtimeSeatsSchema, many=True)

def get_avaiable_seat(showtime_id):

    seats = ShowtimeSeats.query.filter_by(showtime_id=showtime_id, status="AVAILABLE").all()

    if not seats:
        return None, {"error": "No avaiable seats found"}

    return serialize(seats, ShowtimeSeatsSchema, many=True)