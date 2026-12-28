from marshmallow import Schema, fields, validate, validates_schema, ValidationError

def serialize(data, schema_class, many):
    schema = schema_class(many=many)
    return schema.dump(data)

class MovieScheduleSchema(Schema):

    id=fields.Int(dump_only=True)
    movie_id=fields.Int(required=True)
    screen_id=fields.Int(required=True)
    start_date=fields.Date(required=True)
    end_date=fields.Date(allow_none=True, load_default=None)
    day_of_week=fields.List(
        fields.Str(
            validate=validate.OneOf([
                "MONDAY",
                "TUESDAY",
                "WEDNESDAY",
                "THURSDAY",
                "FRIDAY",
                "SATURDAY",
                "SUNDAY"
            ])
        ),
        required=True,
        validate=validate.Length(min=1, error="Select at least one day.")
    )
    status=fields.Str(
        validate=validate.OneOf(['ACTIVE', 'INACTIVE']),
        load_default='ACTIVE'
    )
    created_at=fields.DateTime(dump_only=True)
    updated_at=fields.DateTime(dump_only=True)

    @validates_schema
    def validate_dates(self, data, **kwargs):
        if data.get('end_date') and data.get('start_date'):
            if data['end_date'] < data['start_date']:
                raise ValidationError(
                    "end date must be on or after start date",
                    field_name="end_date"
                )

class ShowTimesSchema(Schema):

    id=fields.Int(dump_only=True)
    schedule_id=fields.Int(allow_none=True, load_default=None)
    movie_id=fields.Int(required=True)
    screen_id=fields.Int(required=True)
    show_date=fields.Date(required=True)
    start_time=fields.DateTime(required=True)
    end_time=fields.DateTime(required=True)
    ticket_price=fields.Decimal(
        required=True, 
        as_string=True, 
        places=2,
        validate=validate.Range(min=0)
    )
    status=fields.Str(
        validate=validate.OneOf(['SCHEDULED', 'CANCELLED', 'COMPLETED']),
        load_default="SCHEDULED"
    )
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @validates_schema
    def validate_dates(self, data, **kwargs):
        if data.get('end_time') and data.get('start_time'):
            if data['end_time'] < data['start_time']:
                raise ValidationError(
                    "end time must be after start time",
                    field_name="end_time"
                )


class ShowtimeSeatsSchema(Schema):

    id = fields.Int(dump_only=True)
    showtime_id = fields.Int(required=True)
    seat_id = fields.Int(required=True)
    status = fields.Str(
        validate=validate.OneOf(['AVAILABLE', 'LOCKED', 'BOOKED']),
        load_default='AVAILABLE'
    )

