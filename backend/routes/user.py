
from flask import Blueprint, render_template, request
from flask import redirect, url_for, session, flash

from extensions import mysql, bcrypt
from models.user import get_user_by_id

user_bp = Blueprint("user", __name__)


@user_bp.route("/tenant/dashboard")
def tenant_dashboard():

    if session.get("role") != "tenant":
        return redirect(url_for("auth.login_page"))

    return render_template("tenant_dashboard.html")


@user_bp.route("/owner/dashboard")
def owner_dashboard():

    if session.get("role") != "owner":
        return redirect(url_for("auth.login_page"))

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        SELECT * FROM properties
        WHERE owner_id = %s
        ORDER BY created_at DESC
        """,
        (session["user_id"],)
    )

    properties = cursor.fetchall()
    cursor.close()

    return render_template(
        "owner_dashboard.html",
        properties=properties
    )


@user_bp.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    user = get_user_by_id(session["user_id"])

    return render_template("profile.html", user=user)


@user_bp.route("/profile/update", methods=["POST"])
def update_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()

    if not full_name:
        flash("Full name is required.", "error")
        return redirect(url_for("user.profile"))

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        UPDATE users
        SET full_name = %s, phone = %s
        WHERE user_id = %s
        """,
        (full_name, phone, session["user_id"])
    )

    mysql.connection.commit()
    cursor.close()

    session["full_name"] = full_name

    flash("Profile updated successfully.", "success")
    return redirect(url_for("user.profile"))


@user_bp.route("/change-password")
def change_password_page():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    return render_template("change_password.html")


@user_bp.route("/change-password", methods=["POST"])
def change_password():

    if "user_id" not in session:
        return redirect(url_for("auth.login_page"))

    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    cursor = mysql.connection.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE user_id = %s",
        (session["user_id"],)
    )

    user = cursor.fetchone()

    if not user or not bcrypt.check_password_hash(
        user["password"], current_password
    ):
        cursor.close()
        flash("Current password is incorrect.", "error")
        return redirect(url_for("user.change_password_page"))

    if len(new_password) < 8 or new_password != confirm_password:
        cursor.close()
        flash("Check your new password.", "error")
        return redirect(url_for("user.change_password_page"))

    hashed = bcrypt.generate_password_hash(
        new_password
    ).decode("utf-8")

    cursor.execute(
        "UPDATE users SET password = %s WHERE user_id = %s",
        (hashed, session["user_id"])
    )

    mysql.connection.commit()
    cursor.close()

    flash("Password changed successfully.", "success")
    return redirect(url_for("user.profile"))
