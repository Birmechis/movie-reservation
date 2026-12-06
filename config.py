import os 
from dotenv import load_dotenv

load_dotenv()

class Config:

    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI') 
    SQLALCHEMY_TRACK_MODIFICATIONS = False 
    SECRET_KEY = os.getenv('SECRET_KEY')

    TMDB_API_KEY = os.getenv('TMDB_API_KEY')
    BASE_URL='https://api.themoviedb.org/3'
    UPLOAD_FOLDER = "static/uploads/poster"