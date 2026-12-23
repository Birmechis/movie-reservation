from app.extension import db
from marshmallow import ValidationError
from app.models.theater import Theaters, Screens, Seats
from app.schemas.theater_schema import(
    TheaterSchema,
    TheaterCreateSchema,
    TheaterUpdateSchema,
    ScreenSchema,
    ScreenCreateSchema,
    ScreenUpdateSchema,
    SeatSchema,
    SeatCreateSchema,
    SeatUpdateSchema,
    serialize
)

def all_theater(page, limit):

    calculate_offset = (page-1) * limit
    total = Theaters.query.count()
    records = Theaters.query.offset(calculate_offset).limit(limit).all()

    return {
        "theater": serialize(records, TheaterSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total
    }

def theater_by_id(theater_id):

    theater = Theaters.query.filter_by(id=theater_id).first()

    if not theater:
        return None, "Theaters not found"

    return {
        "theater": serialize(theater, TheaterSchema),
    }

def theater_creation(data, admin_id):

    schema = TheaterCreateSchema()

    try:
        validated_data  = schema.load(data)
    except ValidationError as e:
        return {
            "error": "Validation failed",
            "messages": e.messages
        }

    existing_theater = Theaters.query.filter_by(name=validated_data['name'], city=validated_data['city']).first()

    if existing_theater:
        return None, "Theaters already exists"

    new_theater = Theaters(
        name=validated_data['name'],
        location=validated_data.get('location'),
        city=validated_data.get('city'),
        latitude=validated_data.get('latitude'),
        longitude=validated_data.get('longitude'),
        description=validated_data.get('description'),
        status=validated_data.get('status')
    )

    db.session.add(new_theater)
    db.session.commit()

    return serialize(new_theater, TheaterSchema), None

def theater_edit(data, theater_id, admin_id):
  
    theater = Theaters.query.get(theater_id)

    if not theater:
        return None, "Theater not found"

    if theater.user_id != admin_id:
        return None, "Forbidden"

    schema = TheaterUpdateSchema()

    try:
        validated_data  = schema.load(data)
    except ValidationError as e:
        return {
            "error": "Validation failed",
            "messages": e.messages
        }

    for key, value in validated_data.items():
        setattr(theater, key, value)

    db.session.commit()

    return serialize(theater, TheaterSchema), None

def theater_deletion(admin_id, theater_id):

    theater = Theaters.query.filter_by(id=theater_id).first()

    if not theater:
        return None, "Theaters not found"

    if theater.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(theater)
    db.session.commit()

    return serialize(theater, TheaterSchema), None

def screens_in_theater(theater_id):

    theater = Theaters.query.get(theater_id)

    if not theater:
        return None, "Theater not found"

    screens = Screens.query.filter_by(theater_id=theater_id).all()

    return {
        "theater_id": theater.id,
        "theater_name": theater.name,
        "screens": serialize(screens, ScreenSchema, many=True)
    }, None

def all_screens(page, limit):

    calculate_offset = (page-1)*limit
    total_count = Screens.query.count()
    records = Screens.query.offset(calculate_offset).limit(limit).all()

    return {
        "screens":serialize(records, ScreenSchema, many=True),
        "page": page,
        "limit": limit,
        "total": total_count
    }

def add_screens(data, admin_id, theater_id):

    schema = ScreenCreateSchema()

    try:
        validated_data  = schema.load(data)
    except ValidationError as e:
        return {
            "error": "Validation failed",
            "messages": e.messages
        }
    
    theater = Theaters.query.get(theater_id)

    if not theater:
        return None, "Theater not found"
    
    existing_screen = Screens.query.filter_by(name=validated_data['name'], screen_type=validated_data['screen_type']).first()

    if existing_screen:
        return None, "Screens already exist"

    new_screen = Screens(
        theater_id=theater.id,
        name=validated_data['name'],
        screen_type=validated_data['screen_type'],
        total_seats=validated_data['total_seats'],
        status=validated_data['status']
    )

    db.session.add(new_screen)
    db.session.commit()

    return serialize(new_screen, ScreenSchema), None

def edit_screens(data, admin_id, screen_id):

       screen = Screens.query.get(screen_id)

       if not screen:
           return None, "Screen not found"

       theater = Theaters.query.get(screen.theater_id)

       if theater.user_id != admin_id:
           return None, "Forbidden"

       schema = ScreenUpdateSchema()

       try:
           validated_data  = schema.load(data)
       except ValidationError as e:
           return {
               "error": "Validation failed",
               "messages": e.messages
            }

       for key, value in validated_data.items():
           setattr(screen, key, value)
       
       db.session.commit()

       return serialize(screen, ScreenSchema), None

def delete_screen(admin_id, screen_id):

    screen = Screens.query.get(screen_id)

    if not screen:
        return None, "screen not found"

    theater = Theaters.query.get(screen.theater_id)

    if theater.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(screen)
    db.session.commit()

    return serialize(screen, ScreenSchema), None

def add_seats(data, admin_id, screen_id):

    schema = SeatCreateSchema()

    try:
        validated_data  = schema.load(data)
    except ValidationError as e:
        return {
            "error": "Validation failed",
            "messages": e.messages
        }

    screens = Screens.query.get(screen_id)

    if not screens:
        return None, "Screens not found"

    existing_seats = Seats.query.filter_by(row=validated_data['row'], seat_number=validated_data['seat_number']).first()

    if existing_seats:
        return None, "Seats already exists"

    new_seat = Seats(
        screen_id=screens.id,
        row=validated_data['row'],
        seat_number=validated_data['seat_number'],
        seat_type=validated_data['seat_type'],
        status=validated_data['status']
    )

    db.session.add(new_seat)
    db.session.commit()

    return serialize(new_seat, SeatSchema), None

def all_seats(page, limit):
     
    calculate_offset = (page-1) * limit
    total = Seats.query.count()
    records = Seats.query.offset(calculate_offset).limit(limit).all()

    return {
        "seats": serialize(records, SeatSchema, many=True),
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
        "seats": serialize(seats, SeatSchema, many=True)
    }, None

def edit_seats(data, admin_id, seat_id):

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

    schema = SeatUpdateSchema()

    try:
        validated_data  = schema.load(data)
    except ValidationError as e:
        return {
            "error": "Validation failed",
            "messages": e.messages
        }

    for key, value in validated_data.items():
        setattr(seats, key, value)

    db.session.commit()

    return serialize(seats, SeatSchema), None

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

    return serialize(seats, SeatSchema), None