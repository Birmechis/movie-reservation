from marshmallow import Schema, fields, validate


def serialize(data, schema_class, many=False):
    schema = schema_class(many=many)
    return schema.dump(data)


class TicketSchema(Schema):

    id = fields.Int(dump_only=True)
    reservation_id = fields.Int(required=True)
    seat_id = fields.Int(required=True)
    ticket_code = fields.Str(dump_only=True)
    price = fields.Decimal(
        required=True,
        as_string=True,
        places=2,
        validate=validate.Range(min=0)
    )
    status = fields.Str(
        validate=validate.OneOf(['ACTIVE', 'USED', 'CANCELLED', 'REFUNDED']),
        load_default='ACTIVE'
    )
    issued_at = fields.DateTime(dump_only=True)
    used_at = fields.DateTime(allow_none=True, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ReservationSchema(Schema):

    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    showtime_id = fields.Int(required=True)
    reservation_code = fields.Str(dump_only=True)
    total_amount = fields.Decimal(
        required=True,
        as_string=True,
        places=2,
        validate=validate.Range(min=0)
    )
    status = fields.Str(
        validate=validate.OneOf(['PENDING', 'CONFIRMED', 'CANCELLED', 'EXPIRED', 'REFUNDED']),
        load_default='PENDING'
    )
    reserved_at = fields.DateTime(dump_only=True)
    expires_at = fields.DateTime(allow_none=True, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    tickets = fields.List(fields.Nested(TicketSchema), dump_only=True)
