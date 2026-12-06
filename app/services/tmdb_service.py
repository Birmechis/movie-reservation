import requests
from flask import current_app

def fetch_movie_data(endpoint, params=None):
    base_url = current_app.config["BASE_URL"]

    url = f"{base_url}/{endpoint}"

    params = params or {}
    params['api_key'] = current_app.config['TMDB_API_KEY']

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    return response.json()

def search_tmdb_movies(query):
    base_url = current_app.config["BASE_URL"]

    url = f"{base_url}/search/movie"

    params = {
        'api_key': current_app.config['TMDB_API_KEY'],
        'query': query
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    return [
        {
            "tmdb_id": movie.get("id"),
            "title": movie.get("title"),
            "release_date": movie.get("release_date"),
            "overview": movie.get("overview"),
            "poster_url": (
                f"https://image.tmdb.org/t/p/w500"
                f"{movie['poster_path']}"
                if movie.get("poster_path") else None
            )
        }
        for movie in data.get('results', [])
    ]