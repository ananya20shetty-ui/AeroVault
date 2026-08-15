from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.models import create_user, get_user_by_email, get_admin_by_email, verify_password

auth_bp = Blueprint("auth", __name__, template_folder="../templates")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = get_user_by_email(email)
        admin = get_admin_by_email(email)
        if user and verify_password(password, user["password"]):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["is_admin"] = False
            flash("Welcome back to AeroVault X.", "success")
            return redirect(url_for("main.dashboard"))
        if admin and verify_password(password, admin["password"]):
            session["user_id"] = admin["id"]
            session["user_name"] = admin["name"]
            session["is_admin"] = True
            flash("Admin access granted.", "success")
            return redirect(url_for("main.admin_dashboard"))
        flash("Invalid credentials. Try again.", "danger")
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm = request.form["confirm_password"]
        if password != confirm:
            flash("Passwords do not match.", "warning")
            return redirect(url_for("auth.register"))
        if get_user_by_email(email) or get_admin_by_email(email):
            flash("Email already registered.", "warning")
            return redirect(url_for("auth.register"))
        create_user(name, email, password)
        flash("Account created. Login to continue.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))
