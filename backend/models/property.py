
from extensions import mysql


def add_property(
    owner_id, title, description, property_type,
    location, rent, utilities, transport,
    facilities, sharing
):
    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        INSERT INTO properties
        (
            owner_id, title, description, property_type,
            location, monthly_rent, utilities_cost,
            transport_cost, facilities, sharing_available
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            owner_id, title, description, property_type,
            location, rent, utilities, transport,
            facilities, sharing
        )
    )

    mysql.connection.commit()
    cursor.close()


def get_all_properties():
    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        SELECT p.*, u.full_name AS owner_name
        FROM properties p
        JOIN users u ON p.owner_id = u.user_id
        WHERE p.status = 'available'
        ORDER BY p.created_at DESC
        """
    )

    properties = cursor.fetchall()
    cursor.close()

    return properties


def get_property_by_id(property_id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        SELECT p.*, u.full_name AS owner_name,
               u.phone AS owner_phone
        FROM properties p
        JOIN users u ON p.owner_id = u.user_id
        WHERE p.property_id = %s
        """,
        (property_id,)
    )

    property_data = cursor.fetchone()
    cursor.close()

    return property_data
