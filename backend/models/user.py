
from extensions import mysql, bcrypt


def create_user(full_name, email, phone, password, role="tenant"):
    cursor = mysql.connection.cursor()

    hashed_password = bcrypt.generate_password_hash(
        password
    ).decode("utf-8")

    cursor.execute(
        """
        INSERT INTO users
        (full_name, email, phone, password, role)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (full_name, email, phone, hashed_password, role)
    )

    mysql.connection.commit()
    cursor.close()


def get_user_by_email(email):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email = %s",
        (email,)
    )

    user = cursor.fetchone()
    cursor.close()

    return user


def get_user_by_id(user_id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        SELECT user_id, full_name, email, phone, role
        FROM users
        WHERE user_id = %s
        """,
        (user_id,)
    )

    user = cursor.fetchone()
    cursor.close()

    return user
