from marshmallow import Schema, fields, validate


def serialize(data, schema_class, many=False):
     schema = schema_class(many=many)
     return schema.dump(data)

    

class GenreSchema(Schema):
    
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)

class ActorSchema(Schema):
    
    id = fields.Int(dump_only=True)
    tmdb_id = fields.Int(required=True)
    full_name = fields.Str(required=True)
    biography = fields.Str(allow_none=True)
    photo_url = fields.Str(allow_none=True)

class MovieGenreSchema(Schema):
    
    movie_id = fields.Int(required=True)
    genre_id = fields.Int(required=True)
    genre_name = fields.Str(dump_only=True)


class MovieActorSchema(Schema):
    
    movie_id = fields.Int(required=True)
    actor_id = fields.Int(required=True)

class MovieSchema(Schema):
  
  id = fields.Int(dump_only=True)
  user_id = fields.Int(dump_only=True)
  tmdb_id = fields.Int(allow_none=True)
  title = fields.Str(required=True, validate=validate.Length(max=120))
  description = fields.Str(required=True)
  duration_minutes = fields.Int(required=True, validate=validate.Range(min=1))
  release_date = fields.Date(required=True)
  language = fields.Str(required=True, validate=validate.Length(max=120))
  poster_url = fields.Url(allow_none=True)
  trailer_url = fields.Url(allow_none=True)
  status = fields.Str(
      validate=validate.OneOf(['COMING_SOON', 'NOW_SHOWING', 'ARCHIVED']),
      allow_none=True,
  )
  created_at = fields.DateTime(dump_only=True)
  updated_at = fields.DateTime(dump_only=True)
  genres = fields.List(fields.Nested(GenreSchema), dump_only=True)
  actors = fields.List(fields.Nested(ActorSchema), dump_only=True)


class MovieCreateSchema(Schema):
    
    tmdb_id=fields.Int(
        required=True,
        error_messages={"required": "TMDB ID is required"}
    )

class MovieUpdateSchema(Schema):
   
    title = fields.Str(validate=validate.Length(max=120))
    description = fields.Str()
    duration_minutes = fields.Int(validate=validate.Range(min=1))
    release_date = fields.Date()
    language = fields.Str(validate=validate.Length(max=120))
    poster_url = fields.Str(validate=validate.Length(max=255))
    trailer_url = fields.Str(validate=validate.Length(max=255))
    status = fields.Str(
        validate=validate.OneOf(['COMING_SOON', 'NOW_SHOWING', 'ARCHIVED'])
    )

