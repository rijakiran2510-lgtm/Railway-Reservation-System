
# Railway Reservation and Waiting List System

## 1. Project Overview

Railway Reservation and Waiting List System is a
Data Structures and Algorithms (DSA) project
developed using Python, HTML, CSS, JavaScript,
Flask and SQLite.

The system allows users to:
- View available trains.
- Book railway tickets.
- Check confirmed reservations.
- Add passengers to a waiting list.
- Cancel booked tickets.
- Automatically promote waiting passengers
  when a confirmed ticket is cancelled.

## 2. Technologies Used

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### Database
- SQLite

### Data Structure
- Queue (FIFO)

## 3. Main DSA Concept

The project implements the Queue data structure.

Queue follows FIFO:

First In, First Out.

The passenger who joins the waiting list first
gets the next available seat first.

### Queue Operations

1. Enqueue: Add passenger to waiting list.
2. Dequeue: Remove the first passenger.
3. Front: View the first passenger.
4. Is Empty: Check whether queue is empty.
5. Display: Show waiting passengers.

## 4. Project Folder Structure

Railway_Reservation_System/

    frontend/
        index.html
        style.css
        script.js

    backend/
        app.py
        database.py
        queue_system.py
        railway.db

    requirements.txt
    README.md

## 5. Installation

### Step 1: Install Python

Install Python and verify it:

    py --version

### Step 2: Install Required Libraries

Open terminal in the project folder:

    py -m pip install -r requirements.txt

### Step 3: Start Backend

Open terminal:

    cd backend

Run:

    py app.py

Backend runs at:

    http://127.0.0.1:5000

### Step 4: Start Frontend

Open frontend/index.html using
VS Code Live Server.

## 6. API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | / | Backend status |
| GET | /api/trains | View all trains |
| POST | /api/book | Book ticket |
| GET | /api/bookings | View bookings |
| POST | /api/cancel | Cancel ticket |

## 7. Working Flow

1. User opens the railway reservation website.
2. User selects a train.
3. User enters passenger details.
4. Frontend sends booking request to Flask.
5. Backend checks available seats.
6. If a seat is available, ticket is confirmed.
7. If no seat is available, passenger joins waiting list.
8. If a confirmed ticket is cancelled, the first
   waiting passenger gets promoted automatically.
9. Database stores booking information.

## 8. Database Tables

### Trains Table
- id
- name
- total_seats
- available_seats

### Bookings Table
- id
- booking_id
- passenger_name
- phone
- train_id
- status
- created_at

## 9. Example

Suppose a train has 5 available seats.

Passenger 1: Confirmed
Passenger 2: Confirmed
Passenger 3: Confirmed
Passenger 4: Confirmed
Passenger 5: Confirmed
Passenger 6: Waiting 1
Passenger 7: Waiting 2

If Passenger 1 cancels:

Passenger 6 becomes Confirmed.
Passenger 7 moves to Waiting 1.

This demonstrates FIFO Queue.

## 10. Project Objective

The objective is to demonstrate the practical
implementation of the Queue data structure
in a real-world railway reservation scenario.
