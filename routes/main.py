from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.helpers import login_required, admin_required
from models.models import (
    add_payment,
    allocate_seat,
    cancel_reservation,
    get_admin_summary,
    get_airport_weather,
    get_dashboard_summary,
    get_favorite_routes,
    get_flight_details,
    get_loyalty_points,
    get_recent_searches,
    get_reservation,
    get_reserved_seats,
    get_top_routes,
    get_active_users,
    get_flight_suggestions,
    get_user_reservations,
    reserve_flight,
    save_search_history,
    search_flights,
)

main_bp = Blueprint("main", __name__, template_folder="../templates")


@main_bp.route("/")
def home():
    recommendations = get_flight_suggestions(None)
    return render_template("index.html", recommendations=recommendations)


@main_bp.route("/about")
def about():
    return render_template("about.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    summary = get_dashboard_summary(user_id)
    loyalty = get_loyalty_points(user_id)
    favorites = get_favorite_routes(user_id)
    recent_searches = get_recent_searches(user_id)
    reservations = get_user_reservations(user_id)
    ai_insights = [
        {"route": "DXB → LHR", "prediction": "+8%", "fare": 1149},
        {"route": "JFK → DOH", "prediction": "-5%", "fare": 899},
        {"route": "SIN → DXB", "prediction": "+12%", "fare": 799},
    ]
    return render_template(
        "dashboard.html",
        summary=summary,
        loyalty=loyalty,
        favorites=favorites,
        recent_searches=recent_searches,
        reservations=reservations,
        ai_insights=ai_insights,
    )


@main_bp.route("/search", methods=["GET", "POST"])
@login_required
def search_flights_route():
    airlines = ["AeroVault X", "SkyMatrix", "LuxeWings", "NovaAir"]
    results = []
    query = {}
    if request.method == "POST":
        origin = request.form["origin"].upper()
        destination = request.form["destination"].upper()
        travel_date = request.form["travel_date"]
        query = {"origin": origin, "destination": destination, "travel_date": travel_date}
        results = search_flights(origin, destination, travel_date)
        save_search_history(session["user_id"], origin, destination, travel_date)
        if not results:
            flash("No premium routes found for your search.", "info")
    return render_template("search_flights.html", results=results, query=query, airlines=airlines)


@main_bp.route("/booking/<int:flight_id>", methods=["GET", "POST"])
@login_required
def booking(flight_id):
    flight = get_flight_details(flight_id)
    if not flight:
        flash("Selected flight not found.", "danger")
        return redirect(url_for("main.search_flights_route"))
    reserved = get_reserved_seats(flight_id)
    if request.method == "POST":
        seat = request.form["seat"]
        travel_class = request.form["travel_class"]
        passengers = int(request.form["passengers"])
        price = flight["base_price"]
        class_multiplier = 1.4 if travel_class == "Business" else 1.0
        total_fare = round((price * class_multiplier + 75) * passengers, 2)
        session["booking"] = {
            "flight_id": flight_id,
            "seat": seat,
            "travel_class": travel_class,
            "passengers": passengers,
            "total_fare": total_fare,
        }
        return redirect(url_for("main.payment"))
    return render_template("booking.html", flight=flight, reserved=reserved)


@main_bp.route("/payment", methods=["GET", "POST"])
@login_required
def payment():
    booking_data = session.get("booking")
    if not booking_data:
        flash("Please select a flight before payment.", "warning")
        return redirect(url_for("main.search_flights_route"))
    flight = get_flight_details(booking_data["flight_id"])
    if request.method == "POST":
        method = request.form["payment_method"]
        reservation_id = reserve_flight(
            session["user_id"],
            booking_data["flight_id"],
            booking_data["seat"],
            booking_data["travel_class"],
            booking_data["passengers"],
            booking_data["total_fare"],
        )
        allocate_seat(booking_data["flight_id"], reservation_id, booking_data["seat"])
        add_payment(reservation_id, booking_data["total_fare"], method)
        session.pop("booking", None)
        flash("Booking confirmed. Your ticket is ready.", "success")
        return redirect(url_for("main.ticket", reservation_id=reservation_id))
    return render_template("payment.html", flight=flight, booking=booking_data)


@main_bp.route("/cancellation", methods=["GET", "POST"])
@login_required
def cancellation():
    reservations = get_user_reservations(session["user_id"])
    if request.method == "POST":
        reservation_id = int(request.form["reservation_id"])
        cancel_reservation(reservation_id, session["user_id"])
        flash("Reservation cancelled and refund scheduled.", "info")
        return redirect(url_for("main.cancellation"))
    return render_template("cancellation.html", reservations=reservations)


@main_bp.route("/ticket/<int:reservation_id>")
@login_required
def ticket(reservation_id):
    ticket = get_reservation(reservation_id)
    if not ticket:
        flash("Ticket not found.", "danger")
        return redirect(url_for("main.dashboard"))
    return render_template("ticket.html", ticket=ticket)


@main_bp.route("/admin")
@admin_required
def admin_dashboard():
    stats = get_admin_summary()
    top_routes = get_top_routes()
    users = get_active_users()
    weather = get_airport_weather()
    return render_template("admin_dashboard.html", stats=stats, top_routes=top_routes, users=users, weather=weather)
