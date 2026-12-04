
# ==========================================
# RAILWAY RESERVATION SYSTEM
# DATABASE MANAGEMENT
# ==========================================

import sqlite3
import os

DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "railway.db"
)


# Connect to database
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # Train Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trains (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            total_seats INTEGER NOT NULL,

            available_seats INTEGER NOT NULL

        )
    """)


    # Passenger Booking Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            booking_id TEXT UNIQUE,

            passenger_name TEXT NOT NULL,

            phone TEXT NOT NULL,

            train_id INTEGER NOT NULL,

            status TEXT NOT NULL,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (train_id) REFERENCES trains(id)

        )
    """)


    # Insert sample trains only once
    cursor.execute("SELECT COUNT(*) FROM trains")

    train_count = cursor.fetchone()[0]


    if train_count == 0:

        sample_trains = [

            ("Green Line Express", 5, 5),

            ("Pakistan Express", 5, 5),

            ("Khyber Mail", 5, 5)

        ]

        cursor.executemany("""
            INSERT INTO trains
            (name, total_seats, available_seats)
            VALUES (?, ?, ?)
        """, sample_trains)


    connection.commit()

    connection.close()


# ==========================================
# GET ALL TRAINS
# ==========================================

def get_all_trains():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM trains ORDER BY id")

    trains = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return trains


# ==========================================
# GET ALL BOOKINGS
# ==========================================

def get_all_bookings():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            bookings.*,
            trains.name AS train_name

        FROM bookings

        JOIN trains
        ON bookings.train_id = trains.id

        WHERE bookings.status IN ('Confirmed', 'Waiting')

        ORDER BY bookings.id ASC
    """)

    bookings = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return bookings
