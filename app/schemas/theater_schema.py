from marshmallow import Schema, fields, validate, validates, ValidationError


def serialize(data, schema_class, many=False):
    schema = schema_class(many=many)
    return schema.dump(data)


class TheaterSchema(Schema):

    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=120),
        error_messages={"required": "Theater name is required"}
    )
    location = fields.Str(allow_none=True, validate=validate.Length(max=255))
    city = fields.Str(allow_none=True, validate=validate.Length(max=120))
    latitude = fields.Decimal(as_string=True, places=8, allow_none=True)
    longitude = fields.Decimal(as_string=True, places=8, allow_none=True)
    description = fields.Str(allow_none=True)
    status = fields.Str(
        validate=validate.OneOf(['ACTIVE', 'INACTIVE', 'MAINTENANCE']),
        load_default='ACTIVE'
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @validates("latitude")
    def validate_latitude(self, value):
        if value is not None and not (-90 <= float(value) <= 90):
            raise ValidationError("Latitude must be between -90 and 90")

    @validates("longitude")
    def validate_longitude(self, value):
        if value is not None and not (-180 <= float(value) <= 180):
            raise ValidationError("Longitude must be between -180 and 180")


class ScreenSchema(Schema):

    id = fields.Int(dump_only=True)
    theater_id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=120),
        error_messages={"required": "Screen name is required"}
    )
    screen_type = fields.Str(
        required=True,
        validate=validate.OneOf(['2D', '3D', 'IMAX', '4DX', 'DOLBY']),
        error_messages={"required": "Screen type is required"}
    )
    total_seats = fields.Int(
        required=True,
        validate=validate.Range(min=1, max=1000),
        error_messages={"required": "Total seats is required"}
    )
    status = fields.Str(
        validate=validate.OneOf(['ACTIVE', 'INACTIVE', 'MAINTENANCE']),
        load_default='ACTIVE'
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class SeatSchema(Schema):

    id = fields.Int(dump_only=True)
    screen_id = fields.Int(dump_only=True)
    row = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=10),
        error_messages={"required": "Row is required"}
    )
    seat_number = fields.Int(
        required=True,
        validate=validate.Range(min=1),
        error_messages={"required": "Seat number is required"}
    )
    seat_type = fields.Str(
        validate=validate.OneOf(['STANDARD', 'VIP', 'PREMIUM', 'RECLINER']),
        load_default='STANDARD'
    )
    status = fields.Str(
        validate=validate.OneOf(['ACTIVE', 'INACTIVE', 'MAINTENANCE']),
        load_default='ACTIVE'
    )