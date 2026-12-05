
from flask import Blueprint, render_template, request
from flask import redirect, url_for, session, flash

from extensions import mysql

admin_bp = Blueprint("admin", __name__)


def admin_required():
    return session.get("role") == "admin"


@admin_bp.route("/admin/dashboard")
def dashboard():

    if not admin_required():
        return redirect(url_for("auth.login_page"))

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()

    cursor.execute(
        """
        SELECT p.*, u.full_name AS owner_name
        FROM properties p
        JOIN users u ON p.owner_id = u.user_id
        ORDER BY p.created_at DESC
        """
    )
    properties = cursor.fetchall()

    cursor.execute(
        """
        SELECT r.*, u.full_name AS tenant_name,
               p.title AS property_title
        FROM rental_requests r
        JOIN users u ON r.tenant_id = u.user_id
        JOIN properties p ON r.property_id = p.property_id
        ORDER BY r.created_at DESC
        """
    )
    requests = cursor.fetchall()

    cursor.close()

    return render_template(
        "admin_dashboard.html",
        users=users,
        properties=properties,
        requests=requests
    )


@admin_bp.route(
    "/admin/property/<int:property_id>/status",
    methods=["POST"]
)
def update_property_status(property_id):

    if not admin_required():
        return redirect(url_for("auth.login_page"))

    status = request.form.get("status")

    if status not in ["available", "rented", "inactive"]:
        flash("Invalid property status.", "error")
        return redirect(url_for("admin.dashboard"))

    cursor = mysql.connection.cursor()

    cursor.execute(
        "UPDATE properties SET status = %s WHERE property_id = %s",
        (status, property_id)
    )

    mysql.connection.commit()
    cursor.close()

    flash("Property status updated.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route(
    "/admin/request/<int:request_id>/status",
    methods=["POST"]
)
def update_request_status(request_id):

    if not admin_required():
        return redirect(url_for("auth.login_page"))

    status = request.form.get("status")

    if status not in ["pending", "accepted", "rejected"]:
        flash("Invalid request status.", "error")
        return redirect(url_for("admin.dashboard"))

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        UPDATE rental_requests
        SET status = %s
        WHERE request_id = %s
        """,
        (status, request_id)
    )

    mysql.connection.commit()
    cursor.close()

    flash("Rental request status updated.", "success")
    return redirect(url_for("admin.dashboard"))
