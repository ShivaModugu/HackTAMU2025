from flask import Blueprint, jsonify, request
from mysql.connector import Error
from werkzeug.security import generate_password_hash


user_route = Blueprint("user", __name__)
db = None

REGISTRATION_FIELDS = {"username", "email", "password"}


class RegistrationValidationError(Exception):
    pass


@user_route.errorhandler(RegistrationValidationError)
def handle_registration_validation_error(error):
    return jsonify({"message": str(error)}), 400


def init_user_blueprint(database):
    global db
    db = database


@user_route.post("/register")
def register_user():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        raise RegistrationValidationError("Request body must be a JSON object.")

    unexpected_fields = sorted(set(payload) - REGISTRATION_FIELDS)
    if unexpected_fields:
        unexpected = ", ".join(f"'{field}'" for field in unexpected_fields)
        allowed = ", ".join(f"'{field}'" for field in sorted(REGISTRATION_FIELDS))
        raise RegistrationValidationError(
            f"Unexpected field(s): {unexpected}. Allowed fields: {allowed}."
        )

    missing_fields = sorted(REGISTRATION_FIELDS - set(payload))
    if missing_fields:
        missing = ", ".join(f"'{field}'" for field in missing_fields)
        raise RegistrationValidationError(
            f"Missing required field(s): {missing}."
        )

    username = payload["username"]
    email = payload["email"]
    password = payload["password"]
    if not isinstance(username, str) or not username.strip():
        raise RegistrationValidationError(
            "Field 'username' must be a non-empty string."
        )
    if not isinstance(email, str) or "@" not in email:
        raise RegistrationValidationError(
            "Field 'email' must be a valid email address."
        )
    if not isinstance(password, str) or not password.strip():
        raise RegistrationValidationError(
            "Field 'password' must be a non-empty string."
        )

    username = username.strip()
    email = email.strip().lower()
    password_hash = generate_password_hash(password)

    try:
        user_id = db.execute_query(
            """
            INSERT INTO Users (Username, Email, Password_Hash)
            VALUES (%s, %s, %s)
            """,
            (username, email, password_hash),
            return_lastrowid=True,
        )
    except Error as error:
        if error.errno == 1062:
            return jsonify({
                "message": "A user with that username or email already exists."
            }), 409
        return jsonify({"message": f"Failed to register user: {error}"}), 500

    return jsonify({
        "user": {
            "user_id": user_id,
            "username": username,
            "email": email,
        }
    }), 201
