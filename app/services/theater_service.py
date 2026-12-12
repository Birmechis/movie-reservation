from app.extension import db
from flask_jwt_extended import get_jwt_identity
from app.models.theater import Theaters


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

def theater_creation(data, admin_id, theater_id):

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

def theater_edit(data, theater_id, admin_id):
  
    if not data or not data.get('name'):
        return None, "Invalid input: theater name is required"

    name=data['name'].strip()
    city=data.get('name')

    theater = Theaters.query.filter_by(name=name, city=city).first()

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


def theater_deletion(admin_id, theater_id):

    theater = Theaters.query.filter_by(id=theater_id).first()

    if not theater:
        return None, "Theaters not found"

    if theater.user_id != admin_id:
        return None, "Forbidden"

    db.session.delete(theater)
    db.session.commit()
