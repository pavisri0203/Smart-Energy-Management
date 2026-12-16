
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from modules.database import get_db_connection


class User(UserMixin):

    def __init__(self, user_id, username, email):
        self.id = user_id
        self.username = username
        self.email = email


def register_user(username, email, password):

    connection = get_db_connection()

    if connection is None:
        return False, "Database connection failed"

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return False, "Email already registered"

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (username, email, password_hash)
        )

        connection.commit()

        return True, "Registration successful"

    except Exception as error:
        connection.rollback()
        print("Registration error:", error)
        return False, "Unable to register user"

    finally:
        if cursor:
            cursor.close()
        connection.close()


def authenticate_user(email, password):

    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user_data = cursor.fetchone()

        if user_data and check_password_hash(
            user_data["password_hash"], password
        ):

            return User(
                user_data["id"],
                user_data["username"],
                user_data["email"]
            )

        return None

    except Exception as error:
        print("Login error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


def get_user_by_id(user_id):

    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, username, email
            FROM users
            WHERE id = %s
            """,
            (user_id,)
        )

        user_data = cursor.fetchone()

        if user_data:
            return User(
                user_data["id"],
                user_data["username"],
                user_data["email"]
            )

        return None

    except Exception as error:
        print("User lookup error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()
