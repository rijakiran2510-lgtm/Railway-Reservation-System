
from flask import Flask, request, jsonify

from database import (
    get_connection,
    initialize_database,
    get_all_trains,
    get_all_bookings
)

from queue_system import Queue

app = Flask(__name__)

@app.after_request
def add_cors_headers(response):

    response.headers["Access-Control-Allow-Origin"] = "*"

    response.headers["Access-Control-Allow-Headers"] = "Content-Type"

    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"

    return response

# Initialize database
initialize_database()


# ======================================
# HOME
# ======================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Railway Reservation System Backend is Running!"
    })


# ======================================
# GET ALL TRAINS
# ======================================

@app.route("/api/trains", methods=["GET"])
def trains():

    return jsonify(get_all_trains())


# ======================================
# BOOK TICKET
# ======================================

@app.route("/api/book", methods=["POST"])
def book_ticket():

    data = request.get_json(silent=True) or {}

    passenger_name = str(data.get("passenger_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    train_id = data.get("train_id")

    if not passenger_name or not phone or train_id is None:
        return jsonify({
            "message": "Please fill all fields."
        }), 400

    try:
        train_id = int(train_id)
    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid train ID."
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT * FROM trains WHERE id = ?",
            (train_id,)
        )

        train = cursor.fetchone()

        if train is None:
            return jsonify({
                "message": "Train not found."
            }), 404

        if train["available_seats"] > 0:

            status = "Confirmed"

            cursor.execute("""
                UPDATE trains
                SET available_seats = available_seats - 1
                WHERE id = ?
            """, (train_id,))

        else:
            status = "Waiting"

        # Insert booking without temporary booking ID
        cursor.execute("""
            INSERT INTO bookings
            (passenger_name, phone, train_id, status)
            VALUES (?, ?, ?, ?)
        """, (
            passenger_name,
            phone,
            train_id,
            status
        ))

        # Generate unique booking ID
        booking_id = f"RB{cursor.lastrowid:05d}"

        cursor.execute("""
            UPDATE bookings
            SET booking_id = ?
            WHERE id = ?
        """, (booking_id, cursor.lastrowid))

        connection.commit()

        if status == "Confirmed":
            message = f"Ticket confirmed! Booking ID: {booking_id}"
        else:
            message = f"Added to waiting list! Booking ID: {booking_id}"

        return jsonify({
            "message": message,
            "booking_id": booking_id,
            "status": status
        })

    except Exception as error:

        connection.rollback()

        return jsonify({
            "message": "Booking error: " + str(error)
        }), 500

    finally:
        connection.close()


# ======================================
# GET ALL BOOKINGS
# ======================================

@app.route("/api/bookings", methods=["GET"])
def bookings():

    booking_list = get_all_bookings()

    positions = {}

    for booking in booking_list:

        if booking["status"] == "Waiting":

            train_id = booking["train_id"]

            positions[train_id] = positions.get(train_id, 0) + 1

            booking["waiting_position"] = positions[train_id]

        else:
            booking["waiting_position"] = None

    return jsonify(booking_list)


# ======================================
# CANCEL TICKET
# ======================================

@app.route("/api/cancel", methods=["POST"])
def cancel_ticket():

    data = request.get_json(silent=True) or {}

    booking_id = data.get("booking_id")

    if not booking_id:
        return jsonify({
            "message": "Booking ID is required."
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT *
            FROM bookings
            WHERE booking_id = ?
            AND status IN ('Confirmed', 'Waiting')
        """, (booking_id,))

        booking = cursor.fetchone()

        if booking is None:
            return jsonify({
                "message": "Active booking not found."
            }), 404

        train_id = booking["train_id"]

        # Cancel a waiting passenger
        if booking["status"] == "Waiting":

            cursor.execute("""
                UPDATE bookings
                SET status = 'Cancelled'
                WHERE booking_id = ?
            """, (booking_id,))

            connection.commit()

            return jsonify({
                "message": "Waiting list booking cancelled.",
                "promoted_booking": None
            })

        # Cancel confirmed ticket
        cursor.execute("""
            UPDATE bookings
            SET status = 'Cancelled'
            WHERE booking_id = ?
        """, (booking_id,))

        # Get waiting passengers in FIFO order
        cursor.execute("""
            SELECT booking_id
            FROM bookings
            WHERE train_id = ?
            AND status = 'Waiting'
            ORDER BY id ASC
        """, (train_id,))

        waiting_passengers = cursor.fetchall()

        # Implement Queue
        waiting_queue = Queue()

        for passenger in waiting_passengers:
            waiting_queue.enqueue(passenger["booking_id"])

        # Promote first waiting passenger
        next_passenger = waiting_queue.dequeue()

        if next_passenger is not None:

            cursor.execute("""
                UPDATE bookings
                SET status = 'Confirmed'
                WHERE booking_id = ?
            """, (next_passenger,))

            message = (
                "Ticket cancelled. "
                + next_passenger
                + " is now confirmed!"
            )

        else:

            # Release the seat
            cursor.execute("""
                UPDATE trains
                SET available_seats = available_seats + 1
                WHERE id = ?
            """, (train_id,))

            message = "Ticket cancelled. Seat is now available."

        connection.commit()

        return jsonify({
            "message": message,
            "promoted_booking": next_passenger
        })

    except Exception as error:

        connection.rollback()

        return jsonify({
            "message": "Cancellation error: " + str(error)
        }), 500

    finally:
        connection.close()


# ======================================
# START FLASK SERVER
# ======================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
