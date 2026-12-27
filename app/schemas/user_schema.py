from marshmallow import Schema, fields, validate, pre_load


def serialize(data, schema_class, many=False):
    schema = schema_class(many=many)
    return schema.dump(data)


class UserSchema(Schema):

    id = fields.Int(dump_only=True)
    full_name = fields.Str(
        required=True,
        validate=[
            validate.Length(min=2, max=50),
            validate.Regexp(
                r"^(?=.*[A-Za-z])[A-Za-z .'-]{2,50}$",
                error="Full name can contain only letters, spaces, hyphens, periods, and apostrophes."
            )
        ],
        error_messages={"required": "Full name is required"}
    )
    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=20),
            validate.Regexp(
                r"^[A-Za-z0-9_.-]+$",
                error="Username can contain only letters, numbers, underscores, hyphens, and periods."
            )
        ],
        error_messages={"required": "Username is required"}
    )
    email = fields.Email(
        required=True,
        error_messages={"required": "Email is required"}
    )
    password = fields.Str(
        required=True,
        load_only=True,
        validate=[
            validate.Length(
                min=8,
                error="Password must be at least 8 characters long."
            ),
            validate.Regexp(
                r"[A-Za-z]",
                error="Password must contain at least one letter."
            ),
            validate.Regexp(
                r"\d",
                error="Password must contain at least one number."
            ),
            validate.Regexp(
                r'[!@#$%^&*(),.?":{}|<>]',
                error="Password must contain at least one special character."
            )
        ],
        error_messages={"required": "Password is required"}
    )
    role = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    @pre_load
    def clean_data(self, data, **kwargs):
        if not isinstance(data, dict):
            return data

        if isinstance(data.get("email"), str):
            data["email"] = data["email"].strip().lower()

        if isinstance(data.get("full_name"), str):
            data["full_name"] = " ".join(data["full_name"].split())

        if isinstance(data.get("username"), str):
            data["username"] = data["username"].strip()

        return data