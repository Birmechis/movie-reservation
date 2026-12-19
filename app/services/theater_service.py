from app.extension import db
from app.models.theater import Theaters, Screens, Seats


def all_theater(page, limit):

    calculate_offset = (page-1) * limit
    total = Theaters.query.count()
    records = Theaters.query.offset(calculate_offset).limit(limit).all()

    return {
        "theater": [theater.to_dict() for theater in records],
        "page": page,
        "limit": limit,
        "total": total
    }

def theater_by_id(theater_id):

    theater = Theaters.query.filter_by(id=theater_id).first()

    if not theater:
        return None, "Theaters not found"

    return {
        "theater": theater.to_dict()
    }

def theater_creation(data, admin_id):

    if not data or not data.get('name'):
        return None, "Invalid input: theater name is required"

    name = data['name'].strip()
    city = data.get('city')

    existing_theater = Theaters.query.filter_by(name=name, city=city).first()

    if existing_theater:
        return None, "Theaters already exists"

    latitude = data.get('latitude')
    longitude = data.get('longitude')

    if latitude is not None and not (-90 <= float(latitude) <= 90):
        return None, "Latitude must be between -90 and 90"
    if longitude is not None and not  (-180 <= float(longitude) <= 180):
        return None, "Longitude must be between -180 and 180"

    new_theater = Theaters(
        name=name,
        location=data.get('location'),
        city=city,
        latitude=latitude,
        longitude=longitude,
        description=data.get('description'),
        status=data.get('status')
    )

    db.session.add(new_theater)
    db.session.commit()

    return new_theater.to_dict(), None

def theater_edit(data, theater_id, admin_id):
  
    if not data or not data.get('name'):
        return None, "Invalid input: theater name is required"

    name=data['name'].strip()
    city=data.get('city')

    theater = Theaters.query.get(theater_id)

    if theater.user_id != admin_id:
        return None, "Forbidden"

    latitude = data.get('latitude')
    longitude = data.get('longitude')
    
    if latitude is not None and not (-90 <= float(latitude) <= 90):
        return None, "Latitude must be between -90 and 90"
    if longitude is not None and not  (-180 <= float(longitude) <= 180):
        return None, "Longitude must be between -180 and 180"
    
    theater.name=name
    theater.location=data.get('location')
    theater.city=city
    theater.latitude=latitude
    theater.longitude=longitude
    theater.status=data.get('status')

    db.session.commit()

    return theater.to_dict(), None


def theater_deletion(admin_id, theater_id):

    theater = Theaters.query.filter_by(id=theater_id).first()

    if not theater:
        return None, "Theaters not found"

    if theater.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(theater)
    db.session.commit()

    return theater.to_dict(), None

def screens_in_theater(theater_id):

    theater = Theaters.query.get(theater_id)

    if not theater:
        return None, "Theater not found"

    screens = Screens.query.filter_by(theater_id=theater_id).all()

    return {
        "theater_id": theater.id,
        "theater_name": theater.name,
        "screens": [screen.to_dict() for screen in screens]
    }, None

def all_screens(page, limit):

    calculate_offset = (page-1)*limit
    total_count = Screens.query.count()
    records = Screens.query.offset(calculate_offset).limit(limit).all()

    return {
        "screens":[screen.to_dict() for screen in records],
        "page": page,
        "limit": limit,
        "total": total_count
    }

def add_screens(data, admin_id, theater_id):

    if not data:
        return None, "Invalid input missing json object"

    name = data.get('name')
    screen_type = data.get('screen_type')
    total_seats = data.get('total_seats')
    status = data.get('status')

    existing_screen = Screens.query.filter_by(name=name, screen_type=screen_type).first()

    if existing_screen:
        return None, "Screens already exist"

    if not name or not screen_type or not status or total_seats is None:
        return None, "name, screen_type, status, and total_seat are required"

    if not isinstance(total_seats, int) or total_seats <= 0:
        return None, "total_seat must be a postive integer"

    theater = Theaters.query.get(theater_id)

    if not theater:
        return None, "Theater not found"

    new_screen = Screens(
        theater_id=theater.id,
        name=name,
        screen_type=screen_type,
        total_seats=total_seats,
        status=status
    )

    db.session.add(new_screen)
    db.session.commit()

    return new_screen.to_dict(), None

def edit_screens(data, admin_id, screen_id):

       if not data:
            return None, "Invalid input missing json object"

       name = data.get('name')
       screen_type = data.get('screen_type')
       total_seats = data.get('total_seats')
       status = data.get('status')

       if not name or not screen_type or not status or total_seats is None:
           return None, "name, screen_type, status, and total_seat are required"

       if not isinstance(total_seats, int) or total_seats <= 0:
           return None, "total_seat must be a postive integer"

       screen = Screens.query.get(screen_id)

       if not screen:
           return None, "Screen not found"

       theater = Theaters.query.get(screen.theater_id)

       if theater.user_id != admin_id:
           return None, "Forbidden"

       screen.name=name
       screen.screen_type=screen_type
       screen.total_seats=total_seats
       screen.status=status

       db.session.commit()

       return screen.to_dict(), None

def delete_screen(admin_id, screen_id):

    screen = Screens.query.get(screen_id)

    if not screen:
        return None, "screen not found"

    theater = Theaters.query.get(screen.theater_id)

    if theater.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(screen)
    db.session.commit()

    return screen.to_dict(), None

def add_seats(data, admin_id, screen_id):
    
    if not data:
        return None, "Invalid input missing json object"

    row = data.get('row')
    seat_number = data.get('seat_number')
    seat_type = data.get('seat_type')
    status = data.get('status')

    if not isinstance(seat_number, int) or seat_number <=0:
        return None, "Seat number must be postive integer"

    screens = Screens.query.get(screen_id)

    if not screens:
        return None, "Screens not found"

    existing_seats = Seats.query.filter_by(row=row, seat_number=seat_number).first()

    if existing_seats:
        return None, "Seats already exists"

    new_seat = Seats(
        screen_id=screens.id,
        row=row,
        seat_number=seat_number,
        seat_type=seat_type,
        status=status
    )

    db.session.add(new_seat)
    db.session.commit()

    return new_seat.to_dict(), None

def all_seats(page, limit):
     
    calculate_offset = (page-1) * limit
    total = Seats.query.count()
    records = Seats.query.offset(calculate_offset).limit(limit).all()

    return {
        "seats": [seat.to_dict() for seat in records],
        "page": page,
        "limit": limit,
        "total": total
    }
def seat_in_screens(screen_id):

    screens = Screens.query.get(screen_id)

    if not screens:
        return None, "Screens not found"

    seats = Seats.query.filter_by(screen_id=screen_id).all()

    return {
        "screen_id": screens.id,
        "screen_name": screens.name,
        "seats": [seat.to_dict() for seat in seats]
    }, None

def edit_seats(data, admin_id, seat_id):
     
    if not data:
        return None, "Invalid input missing json object"

    row = data.get('row')
    seat_number = data.get('seat_number')
    seat_type = data.get('seat_type')
    status = data.get('status')

    if not isinstance(seat_number, int) or seat_number <=0:
        return None, "Seat number must be postive integer"

    seats = Seats.query.get(seat_id)

    if not seats:
        return None, "Seats not found"

    screens = Screens.query.get(seats.screen_id)

    if not screens:
        return None, "Screens not found"

    theaters = Theaters.query.get(screens.theater_id)

    if not theaters:
        return None, "Theater not found"

    if theaters.user_id != admin_id:
        return None, "Forbidden"

    seats.row=row
    seats.seat_number=seat_number
    seats.seat_type=seat_type
    seats.status=status

    db.session.commit()

    return seats.to_dict(), None

def remove_seat(admin_id, seat_id):

    seats = Seats.query.get(seat_id)

    if not seats:
        return None, "Seats not found"

    screens = Screens.query.get(seats.screen_id)

    if not screens:
        return None, "Screens not found"

    theaters = Theaters.query.get(screens.theater_id)

    if not theaters:
        return None, "Theater not found"

    if theaters.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(seats)
    db.session.commit()

    return seats.to_dict(), None