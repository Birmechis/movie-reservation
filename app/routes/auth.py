import re
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required
from app.models import Users
from app.extension import db

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-]+$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_.-]{3,20}$")
FULL_NAME_REGEX = re.compile(r"^[a-zA-Z\s'.-]{2,50}$")

auth_bp = Blueprint('auth', __name__)

def validate_auth(data, is_signup=True):

    if not isinstance(data, dict) or not data:
        return None, (jsonify({
            "error": "Invalid input data. Expected a non-empty JSON object."
        }), 400)

    email = data.get('email')
    password = data.get('password')

    if not isinstance(email, str) or not isinstance(password, str):
        return None, (jsonify({
            "error": "Invalid email or password. Expected string values."
        }), 400)
    
    email = email.strip().lower()

    if not EMAIL_REGEX.match(email):
        return None, (jsonify({
            "error": "Invalid email format."
        }), 400)

    if not password or not password.strip():
        return None, (jsonify({
            "error": "Please provide a non-empty value for the password."
        }), 400)

    cleaned_data = {
        "email": email,
        "password": password
    }

    if is_signup:
        
        full_name = data.get('full_name')

        if not isinstance(full_name, str):
            return None, (jsonify({
                "error": "Invalid full name. Expected a string value."
            }), 400)

        full_name = " ".join(full_name.split())

        if not FULL_NAME_REGEX.match(full_name):
            return None, (jsonify({
                "error": "Invalid  full name. Must be 2-50 character and contain only letters, spaces, hyphens, periods, or apostrophes."
            }), 400)

        username = data.get('username')

        if not isinstance(username, str):
            return None, (jsonify({
                "error": "Invalid username. Expected a string value."
            }), 400)

        username = username.strip()
        if not USERNAME_REGEX.match(username):
            return None, (jsonify({
                "error": "Invalid username format. Username must be 3-20 characters long and can contain letters, numbers, underscores, hyphens, and periods."
            }), 400)

        if len(password) < 8:
            return None, (jsonify({
                "error": "Password must be at least 8 characters long."
            }), 400)

        if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password) or not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return None, (jsonify({
                "error": "Password must contain at least one letter and one number and special character."
            }), 400)

        cleaned_data["full_name"] = full_name
        cleaned_data["username"] = username

    return cleaned_data, None


@auth_bp.route('/signup', methods=['POST'])
def signup():

    if not request.is_json:
        return jsonify({
            "error": "Missing JSON in request"
        }), 415

    cleaned, error = validate_auth(request.get_json(silent=True), is_signup=True)

    if error:
        return error

    existing_user = Users.query.filter_by(username=cleaned['username'], email=cleaned['email']).first()

    if existing_user:
        return jsonify({
            "error": "User already exists."
        }), 409

    hashed_password = generate_password_hash(cleaned['password'])
    
    new_user = Users(
        full_name = cleaned['full_name'],
        username = cleaned['username'],
        email = cleaned['email'],
        password_hash = hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "msg": "User created successfully"
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():

       if not request.is_json:
            return jsonify({
                "error": "Missing JSON in request"
            }), 415

       cleaned, error = validate_auth(request.get_json(silent=True), is_signup=False)

       if error:
           return error

       user = Users.query.filter_by(email=cleaned['email']).first()

       if not user:
           return jsonify({
               "error": "Invalid email or password."
           }), 401

       if not check_password_hash(user.password_hash, cleaned['password']):
          return jsonify({
              "error": "Invalid email or password."
          }), 401

       token = create_access_token(identity=str(user.id))
       refresh_token = create_refresh_token(identity=str(user.id))

       return jsonify({
           "msg": "Login successfully.",
           "token": token,
           "refresh_token": refresh_token
       }), 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({
        "msg": "Logged out successfully"
    }), 200

@auth_bp.route('/refresh-token', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    current_user = get_jwt_identity()
    new_token = create_access_token(identity=str(current_user))

    return jsonify({
        "new-token": new_token
    }), 200