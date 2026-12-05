
from flask import Blueprint, request, redirect, url_for
from flask import session, flash, render_template

from models.user import create_user, get_user_by_email
from extensions import bcrypt

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login-page")
def login_page():
    return render_template("login.html")


@auth_bp.route("/register-page")
def register_page():
    return render_template("register.html")


@auth_bp.route("/register", methods=["POST"])
def register():

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    phone = request.form.get("phone", "").strip()
    password = request.form.get("password", "")
    confirm = request.form.get("confirm_password", "")
    role = request.form.get("role", "tenant")

    if not all([full_name, email, password, confirm]):
        flash("Please fill all required fields.", "error")
        return redirect(url_for("auth.register_page"))

    if role not in ["tenant", "owner"]:
        flash("Invalid account type.", "error")
        return redirect(url_for("auth.register_page"))

    if password != confirm:
        flash("Passwords do not match.", "error")
        return redirect(url_for("auth.register_page"))

    if len(password) < 8:
        flash("Password must contain at least 8 characters.", "error")
        return redirect(url_for("auth.register_page"))

    if get_user_by_email(email):
        flash("Email is already registered.", "error")
        return redirect(url_for("auth.register_page"))

    try:
        create_user(full_name, email, phone, password, role)
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("auth.login_page"))

    except Exception:
        flash("Registration failed. Please try again.", "error")
        return redirect(url_for("auth.register_page"))


@auth_bp.route("/login", methods=["POST"])
def login():

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = get_user_by_email(email)

    if user and bcrypt.check_password_hash(
        user["password"], password
    ):
        session.clear()
        session["user_id"] = user["user_id"]
        session["full_name"] = user["full_name"]
        session["role"] = user["role"]

        if user["role"] == "admin":
            return redirect(url_for("admin.dashboard"))

        if user["role"] == "owner":
            return redirect(url_for("user.owner_dashboard"))

        return redirect(url_for("user.tenant_dashboard"))

    flash("Invalid email or password.", "error")
    return redirect(url_for("auth.login_page"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("home"))
