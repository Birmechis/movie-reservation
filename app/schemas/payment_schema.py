from marshmallow import Schema, fields, validate


def serialize(data, schema_class, many=False):
    schema = schema_class(many=many)
    return schema.dump(data)


class PaymentSchema(Schema):

    id = fields.Int(dump_only=True)
    reservation_id = fields.Int(required=True)

    amount = fields.Decimal(
        required=True,
        as_string=True,
        places=2,
        validate=validate.Range(min=0.01)
    )

    currency = fields.Str(
        validate=validate.OneOf(['USD', 'ETB']),
        load_default='ETB'
    )

    payment_method = fields.Str(
       required=True,
       validate=validate.OneOf([ 
           'CARD',
           'TELEBIRR',
           'CBEBIRR',
           'AWASH',
           'CBE',
           'MPESA'
        ]),
        load_default='CARD'
    )

    tx_ref = fields.Str(
        required=True, 
        dump_only=True, 
        validate=validate.Length(min=1, max=100)
    )
    transaction_id = fields.Str(
        allow_none=True, 
        dump_only=True, 
        validate=validate.Length(max=255)
    )

    status = fields.Str(
        validate=validate.OneOf([
            'PENDING',
            'PROCESSING',
            'SUCCESS',
            'FAILED',
            'CANCELLED',
            'REFUNDED',
            'PARTIALLY_REFUNDED'
        ]),
        load_default='PENDING'
    )

    paid_at = fields.DateTime(allow_none=True, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class RefundSchema(Schema):

    id = fields.Int(dump_only=True)
    payment_id = fields.Int(required=True)

    amount = fields.Decimal(
        required=True,
        as_string=True,
        places=2,
        validate=validate.Range(min=0.01)
    )

    reason = fields.Str(
        allow_none=True,
        validate=validate.Length(max=255)
    )

    refund_transaction_id = fields.Str(allow_none=True, dump_only=True)

    status = fields.Str(
        validate=validate.OneOf([
            'PENDING',
            'SUCCESS',
            'FAILED'
        ]),
        load_default='PENDING'
    )

    refunded_at = fields.DateTime(allow_none=True, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)