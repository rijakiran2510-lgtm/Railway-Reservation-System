
// ======================================
// RAILWAY RESERVATION SYSTEM
// Frontend JavaScript
// ======================================

const API_URL = "http://127.0.0.1:5000";


// HTML Elements

const bookingForm = document.getElementById("bookingForm");

const passengerName = document.getElementById("passengerName");

const phone = document.getElementById("phone");

const trainSelect = document.getElementById("train");

const bookingMessage = document.getElementById("bookingMessage");

const reservationTable = document.getElementById("reservationTable");

const waitingTable = document.getElementById("waitingTable");


// ======================================
// 1. LOAD TRAINS
// ======================================

async function loadTrains() {

    try {

        const response = await fetch(`${API_URL}/api/trains`);

        if (!response.ok) {
            throw new Error("Could not load trains");
        }

        const trains = await response.json();

        trainSelect.innerHTML =
            '<option value="">Select a train</option>';

        trains.forEach(train => {

            const option = document.createElement("option");

            option.value = train.id;

            option.textContent =
                `${train.name} - Available Seats: ${train.available_seats}`;

            trainSelect.appendChild(option);

        });

    }

    catch (error) {

        trainSelect.innerHTML =
            '<option value="">Backend not connected</option>';

        console.error("Train loading error:", error);

    }

}


// ======================================
// 2. BOOK TICKET
// ======================================

bookingForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const passenger = passengerName.value.trim();

    const passengerPhone = phone.value.trim();

    const selectedTrain = trainSelect.value;


    if (!passenger || !passengerPhone || !selectedTrain) {

        showMessage("Please fill all fields.", "error");

        return;

    }


    try {

        const response = await fetch(`${API_URL}/api/book`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                passenger_name: passenger,

                phone: passengerPhone,

                train_id: Number(selectedTrain)

            })

        });


        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Booking failed");
        }

        showMessage(
            data.message || "Booking successful!",
            "success"
        );

        bookingForm.reset();

        await loadData();

        await loadTrains();

    }

    catch (error) {

        showMessage(error.message, "error");

        console.error("Booking error:", error);

    }

});


// ======================================
// 3. LOAD BOOKINGS AND WAITING LIST
// ======================================

async function loadData() {

    try {

        const response = await fetch(`${API_URL}/api/bookings`);

        if (!response.ok) {
            throw new Error("Could not load bookings");
        }

        const bookings = await response.json();


        const confirmed = bookings.filter(
            booking => booking.status === "Confirmed"
        );

        const waiting = bookings.filter(
            booking => booking.status === "Waiting"
        );


        // Update Dashboard Statistics

        document.getElementById("totalBookings").textContent =
            bookings.length;

        document.getElementById("confirmedTickets").textContent =
            confirmed.length;

        document.getElementById("waitingPassengers").textContent =
            waiting.length;


        // Update Confirmed Reservations

        renderConfirmed(confirmed);


        // Update Waiting List

        renderWaiting(waiting);

    }

    catch (error) {

        console.error("Data loading error:", error);

        reservationTable.innerHTML = `
            <tr>
                <td colspan="5">Unable to connect to backend.</td>
            </tr>
        `;

        waitingTable.innerHTML = `
            <tr>
                <td colspan="6">Unable to connect to backend.</td>
            </tr>
        `;

    }

}


// ======================================
// 4. DISPLAY CONFIRMED RESERVATIONS
// ======================================

function renderConfirmed(bookings) {

    reservationTable.innerHTML = "";

    if (bookings.length === 0) {

        reservationTable.innerHTML = `
            <tr>
                <td colspan="5">No confirmed reservations.</td>
            </tr>
        `;

        return;

    }


    bookings.forEach(booking => {

        const row = document.createElement("tr");

        row.innerHTML = `

            <td>${escapeHTML(booking.booking_id)}</td>

            <td>${escapeHTML(booking.passenger_name)}</td>

            <td>${escapeHTML(booking.train_name)}</td>

            <td>
                <span class="status confirmed">
                    Confirmed
                </span>
            </td>

            <td>
                <button
                    class="cancel-btn"
                    data-id="${escapeHTML(booking.booking_id)}">
                    Cancel
                </button>
            </td>

        `;

        reservationTable.appendChild(row);

    });

}


// ======================================
// 5. DISPLAY WAITING LIST
// ======================================

function renderWaiting(bookings) {

    waitingTable.innerHTML = "";

    if (bookings.length === 0) {

        waitingTable.innerHTML = `
            <tr>
                <td colspan="6">No waiting passengers.</td>
            </tr>
        `;

        return;

    }


    bookings.forEach((booking, index) => {

        const row = document.createElement("tr");

        row.innerHTML = `

            <td>${booking.waiting_position || index + 1}</td>

            <td>${escapeHTML(booking.booking_id)}</td>

            <td>${escapeHTML(booking.passenger_name)}</td>

            <td>${escapeHTML(booking.train_name)}</td>

            <td>
                <span class="status waiting">
                    Waiting
                </span>
            </td>

            <td>
                <button
                    class="cancel-btn"
                    data-id="${escapeHTML(booking.booking_id)}">
                    Cancel
                </button>
            </td>

        `;

        waitingTable.appendChild(row);

    });

}


// ======================================
// 6. CANCEL TICKET
// ======================================

document.addEventListener("click", async function(event) {

    if (!event.target.classList.contains("cancel-btn")) {
        return;
    }

    const bookingId = event.target.dataset.id;

    const confirmCancel = confirm(
        "Are you sure you want to cancel this ticket?"
    );

    if (!confirmCancel) {
        return;
    }


    try {

        const response = await fetch(`${API_URL}/api/cancel`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                booking_id: bookingId

            })

        });


        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Cancellation failed");
        }

        showMessage(
            data.message || "Ticket cancelled successfully!",
            "success"
        );

        await loadData();

        await loadTrains();

    }

    catch (error) {

        showMessage(error.message, "error");

        console.error("Cancellation error:", error);

    }

});


// ======================================
// 7. SHOW SUCCESS OR ERROR MESSAGE
// ======================================

function showMessage(message, type) {

    bookingMessage.textContent = message;

    bookingMessage.className = `message ${type}`;

}


// ======================================
// 8. SAFE HTML TEXT
// ======================================

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, function(char) {

        const entities = {

            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"

        };

        return entities[char];

    });

}


// ======================================
// 9. START APPLICATION
// ======================================

loadTrains();

loadData();

