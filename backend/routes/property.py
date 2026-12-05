
from flask import Blueprint, render_template, request
from flask import redirect, url_for, session, flash

from extensions import mysql
from models.property import (
    add_property,
    get_all_properties,
    get_property_by_id
)

property_bp = Blueprint("property", __name__)


@property_bp.route("/properties")
def property_list():

    search = request.args.get("search", "").strip()

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        SELECT p.*, u.full_name AS owner_name
        FROM properties p
        JOIN users u ON p.owner_id = u.user_id
        WHERE p.status = 'available'
        AND (p.title LIKE %s OR p.location LIKE %s)
        ORDER BY p.created_at DESC
        """,
        (f"%{search}%", f"%{search}%")
    )

    properties = cursor.fetchall()
    cursor.close()

    return render_template(
        "property_list.html",
        properties=properties
    )


@property_bp.route("/property/<int:property_id>")
def property_details(property_id):

    property_data = get_property_by_id(property_id)

    if not property_data:
        return "Property not found", 404

    return render_template(
        "property_details.html",
        property=property_data
    )


@property_bp.route("/property/add", methods=["POST"])
def add_new_property():

    if session.get("role") != "owner":
        return redirect(url_for("auth.login_page"))

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    property_type = request.form.get("property_type", "")
    location = request.form.get("location", "").strip()
    rent = request.form.get("monthly_rent", "")
    utilities = request.form.get("utilities_cost", "0")
    transport = request.form.get("transport_cost", "0")
    facilities = request.form.get("facilities", "")
    sharing = request.form.get("sharing_available") == "yes"

    try:
        rent = float(rent)
        utilities = float(utilities or 0)
        transport = float(transport or 0)

        if not title or not location or rent <= 0:
            raise ValueError

        if utilities < 0 or transport < 0:
            raise ValueError

        add_property(
            session["user_id"],
            title,
            description,
            property_type,
            location,
            rent,
            utilities,
            transport,
            facilities,
            sharing
        )

        flash("Property added successfully.", "success")

    except (ValueError, TypeError):
        flash("Please enter valid property details.", "error")

    except Exception:
        mysql.connection.rollback()
        flash("Could not add property.", "error")

    return redirect(url_for("user.owner_dashboard"))


@property_bp.route("/compare")
def compare():

    ids = request.args.getlist("id")
    selected = []

    for property_id in ids[:3]:

        if property_id.isdigit():

            item = get_property_by_id(int(property_id))

            if item and item["status"] == "available":

                item["total_cost"] = (
                    float(item["monthly_rent"])
                    + float(item["utilities_cost"] or 0)
                    + float(item["transport_cost"] or 0)
                )

                selected.append(item)

    return render_template(
        "compare.html",
        properties=selected
    )


@property_bp.route(
    "/rental-request/<int:property_id>",
    methods=["POST"]
)
def rental_request(property_id):

    if session.get("role") != "tenant":
        flash("Please login as a tenant.", "error")
        return redirect(url_for("auth.login_page"))

    property_data = get_property_by_id(property_id)

    if not property_data or property_data["status"] != "available":
        flash("Property is not available.", "error")
        return redirect(url_for("property.property_list"))

    message = request.form.get("message", "").strip()

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        INSERT INTO rental_requests
        (tenant_id, property_id, message)
        VALUES (%s, %s, %s)
        """,
        (session["user_id"], property_id, message)
    )

    mysql.connection.commit()
    cursor.close()

    flash("Rental request sent successfully.", "success")

    return redirect(
        url_for(
            "property.property_details",
            property_id=property_id
        )
    )
