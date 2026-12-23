import re
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from app.models import Users
from app.extension import db
from marshmallow import ValidationError
from app.schemas.user_schema import UserCreateSchema, UserLoginSchema, UserSchema, serialize


def register_user(data):

    schema = UserCreateSchema()

    try:
        validate_data = schema.load(data)
    except ValidationError as err:
        return {"error": "Validation failed", "messages": err.messages}, 400

    exising_user = Users.query.filter_by(
        (Users.username == validate_data['username'], Users.email == validate_data['email'])
    ).first()

    if exising_user:
        return {"error": "User with this email or username already exists"}, 409

    new_user = Users(
        full_name=validate_data['full_name'],
        username=validate_data['username'],
        email=validate_data['email'],
        password_hash=generate_password_hash(validate_data['password']),
        role=validate_data['role']
    )

    db.session.add(new_user)
    db.session.commit()

    return {
        "msg": "User created successfully",
        "user": serialize(new_user, UserSchema)
    }, 201

def authenticate_user(data):

    schema = UserLoginSchema()

    try:
        validate_data = schema.load(data)
    except ValidationError as err:
        return {"error": "Validation failed", "messages": err.messages}, 400

    user = Users.query.filter_by(email=validate_data['email']).first()

    if not user or not check_password_hash(user.password_hash, validate_data['password']):
        return {"error": "Invalid email or password"}, 401

    token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return {
        "msg": "Login successfully",
        "token": token,
        "refresh_token": refresh_token
    }, 200

def refresh_user_token(user_id):
    new_token = create_access_token(identity=str(user_id))
    return {"new_token": new_token}, 200