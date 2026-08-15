from werkzeug.security import generate_password_hash, check_password_hash
from config.db_config import get_connection


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password, hashed):
    return check_password_hash(hashed, password)


def query_db(query, args=(), one=False, commit=False):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, args)
        if commit:
            conn.commit()
        if query.strip().upper().startswith("SELECT"):
            result = cursor.fetchall()
            return result[0] if one and result else result
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def create_user(name, email, password):
    hashed = hash_password(password)
    return query_db(
        "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
        (name, email, hashed),
        commit=True,
    )


def get_user_by_email(email):
    return query_db("SELECT * FROM users WHERE email=%s", (email,), one=True)


def get_admin_by_email(email):
    return query_db("SELECT * FROM admins WHERE email=%s", (email,), one=True)


def save_search_history(user_id, origin, destination, travel_date):
    return query_db(
        "INSERT INTO search_history (user_id, origin, destination, travel_date) VALUES (%s, %s, %s, %s)",
        (user_id, origin, destination, travel_date),
        commit=True,
    )


def search_flights(origin, destination, travel_date):
    return query_db(
        "SELECT f.*, a1.city AS origin_city, a2.city AS destination_city, \
        CONCAT(f.duration, ' hrs') AS duration_label, \
        IF(f.seats_available>0, 'Available', 'Full') AS availability \
        FROM flights f \
        JOIN airports a1 ON f.origin_airport = a1.code \
        JOIN airports a2 ON f.destination_airport = a2.code \
        WHERE f.origin_airport=%s AND f.destination_airport=%s AND f.departure_date=%s",
        (origin, destination, travel_date),
    )


def get_flight_by_id(flight_id):
    return query_db("SELECT * FROM flights WHERE id=%s", (flight_id,), one=True)


def get_flight_details(flight_id):
    return query_db(
        "SELECT f.*, a1.name AS origin_name, a2.name AS destination_name FROM flights f "
        "JOIN airports a1 ON f.origin_airport=a1.code "
        "JOIN airports a2 ON f.destination_airport=a2.code WHERE f.id=%s", (flight_id,), one=True
    )


def get_reserved_seats(flight_id):
    rows = query_db("SELECT seat_number FROM seat_allocations WHERE flight_id=%s AND status='booked'", (flight_id,))
    return [row["seat_number"] for row in rows]


def reserve_flight(user_id, flight_id, seat_number, travel_class, passengers, total_fare, status="Confirmed"):
    return query_db(
        "INSERT INTO reservations (user_id, flight_id, seat_number, travel_class, passengers, total_fare, status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (user_id, flight_id, seat_number, travel_class, passengers, total_fare, status),
        commit=True,
    )


def allocate_seat(flight_id, reservation_id, seat_number):
    return query_db(
        "INSERT INTO seat_allocations (flight_id, reservation_id, seat_number, status) VALUES (%s, %s, %s, 'booked')",
        (flight_id, reservation_id, seat_number),
        commit=True,
    )


def add_payment(reservation_id, amount, method):
    return query_db(
        "INSERT INTO payments (reservation_id, amount, method, status) VALUES (%s, %s, %s, 'Successful')",
        (reservation_id, amount, method),
        commit=True,
    )


def get_user_reservations(user_id):
    return query_db(
        "SELECT r.*, f.flight_number, f.origin_airport, f.destination_airport, f.departure_date, f.departure_time, f.arrival_time, f.base_price "
        "FROM reservations r JOIN flights f ON r.flight_id=f.id WHERE r.user_id=%s ORDER BY r.created_at DESC", (user_id,)
    )


def get_reservation(reservation_id):
    return query_db(
        "SELECT r.*, u.name AS user_name, u.email, f.flight_number, f.origin_airport, f.destination_airport, f.departure_date, f.departure_time, f.arrival_time, f.airline "
        "FROM reservations r JOIN users u ON r.user_id=u.id JOIN flights f ON r.flight_id=f.id WHERE r.id=%s", (reservation_id,), one=True)


def cancel_reservation(reservation_id, user_id):
    result = query_db(
        "UPDATE reservations SET status='Cancelled', refund_amount=ROUND(total_fare*0.75,2) WHERE id=%s AND user_id=%s AND status='Confirmed'",
        (reservation_id, user_id),
        commit=True,
    )
    return result


def get_recent_searches(user_id):
    return query_db(
        "SELECT origin, destination, travel_date, created_at FROM search_history WHERE user_id=%s ORDER BY created_at DESC LIMIT 5", (user_id,)
    )


def get_favorite_routes(user_id):
    return query_db(
        "SELECT origin, destination, COUNT(*) AS uses FROM search_history WHERE user_id=%s GROUP BY origin, destination ORDER BY uses DESC LIMIT 5", (user_id,)
    )


def get_loyalty_points(user_id):
    points = query_db("SELECT points FROM loyalty_points WHERE user_id=%s", (user_id,), one=True)
    return points["points"] if points else 0


def get_dashboard_summary(user_id):
    total = query_db("SELECT COUNT(*) AS bookings, SUM(total_fare) AS spent FROM reservations WHERE user_id=%s", (user_id,), one=True)
    future = query_db(
        "SELECT COUNT(*) AS upcoming FROM reservations r "
        "JOIN flights f ON r.flight_id=f.id "
        "WHERE r.user_id=%s AND f.departure_date >= CURDATE()",
        (user_id,),
        one=True,
    )
    return {
        "bookings": total["bookings"],
        "spent": float(total["spent"] or 0),
        "upcoming": future["upcoming"],
    }


def get_admin_summary():
    bookings = query_db("SELECT COUNT(*) AS total_bookings FROM reservations", one=True)
    revenue = query_db("SELECT ROUND(SUM(amount),2) AS total_revenue FROM payments", one=True)
    users = query_db("SELECT COUNT(*) AS active_users FROM users", one=True)
    cancellations = query_db("SELECT COUNT(*) AS cancelled FROM reservations WHERE status='Cancelled'", one=True)
    occupancy = query_db("SELECT ROUND(AVG((total_seats-seats_available)/total_seats)*100,2) AS occupancy FROM flights", one=True)
    return {
        "total_bookings": bookings["total_bookings"],
        "total_revenue": float(revenue["total_revenue"] or 0),
        "active_users": users["active_users"],
        "cancelled": cancellations["cancelled"],
        "occupancy": float(occupancy["occupancy"] or 0),
    }


def get_top_routes():
    return query_db(
        "SELECT f.origin_airport, f.destination_airport, COUNT(r.id) AS count FROM reservations r "
        "JOIN flights f ON r.flight_id=f.id GROUP BY f.origin_airport, f.destination_airport ORDER BY count DESC LIMIT 5"
    )


def get_active_users():
    return query_db("SELECT name, email FROM users ORDER BY created_at DESC LIMIT 4")


def get_airport_weather():
    return query_db("SELECT code, city, weather FROM airports ORDER BY code LIMIT 4")


def get_flight_suggestions(user_id):
    return query_db(
        "SELECT f.id, f.flight_number, f.origin_airport, f.destination_airport, f.departure_date, f.departure_time, f.base_price "
        "FROM flights f ORDER BY f.seats_available DESC LIMIT 4"
    )
