import streamlit as st
from style import apply_styles
import mysql.connector
import random

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Shamika@7.m",
        database="RailwayDB"
    )

# ---------------- FETCH TRAINS FROM DB ----------------
def get_trains():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            train_id,
            train_name AS name,
            source AS `from`,
            destination AS `to`,
            departure_time AS time,
            800 AS price
        FROM Trains
    """)

    trains = cursor.fetchall()
    conn.close()
    return trains

# ---------------- UI SETUP ----------------
st.set_page_config(layout="wide")
apply_styles()

if "page" not in st.session_state:
    st.session_state.page = "Search Train"

if "seat" not in st.session_state:
    st.session_state.seat = None

if "bookings" not in st.session_state:
    st.session_state.bookings = []

st.title("🚆RailConnect")
st.write("Connecting Every Journey")
st.markdown("---")

# ---------------- NAVIGATION ----------------
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    if st.button("Search Train"):
        st.session_state.page = "Search Train"

with col2:
    if st.button("Book Tickets"):
        st.session_state.page = "Book Tickets"

with col3:
    if st.button("My Bookings"):
        st.session_state.page = "My Bookings"

with col4:
    if st.button("Cancel Ticket"):
        st.session_state.page = "Cancel Ticket"

with col5:
    if st.button("Seat Map"):
        st.session_state.page = "Seat Map"

st.markdown("---")

# ---------------- LOAD DATA ----------------
trains = get_trains()
stations = sorted(list(set([t["from"] for t in trains] + [t["to"] for t in trains])))

# =========================================================
# 🔍 SEARCH TRAIN
# =========================================================
if st.session_state.page == "Search Train":
    st.header(" Search Train")

    col1, col2 = st.columns(2)

    with col1:
        source = st.selectbox("FROM", stations)

    with col2:
        destination = st.selectbox("TO", stations)

    st.date_input("JOURNEY DATE")

    if st.button("Search"):
        results = [t for t in trains if t["from"] == source and t["to"] == destination]

        if results:
            for t in results:
                st.success(f"🚆 {t['name']} | Time: {t['time']}")
        else:
            st.error("No trains found!")

# =========================================================
# 🎟 BOOK TICKETS
# =========================================================
elif st.session_state.page == "Book Tickets":
    st.header(" Book Tickets")

    name = st.text_input("Enter Name")

    col1, col2 = st.columns(2)
    with col1:
        source = st.selectbox("From", stations)
    with col2:
        destination = st.selectbox("To", stations)

    journey_date = st.date_input("Journey Date")

    filtered_trains = [t for t in trains if t["from"] == source and t["to"] == destination]

    if filtered_trains:
        selected_train = st.selectbox(
            "Available Trains",
            filtered_trains,
            format_func=lambda t: f'{t["name"]} ({t["time"]})'
        )

        amount = selected_train["price"]
        st.success(f" Ticket Price: ₹{amount}")
        st.markdown("---")

        train_id = selected_train["train_id"]

        # 🔹 Fetch seat availability
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT seat_number, is_available FROM Seats WHERE train_id=%s AND journey_date=%s",
            (train_id, str(journey_date))
        )

        seat_data = cursor.fetchall()
        conn.close()

        seat_status = {seat: status for seat, status in seat_data}

        st.subheader("Select Seat")

        seats = [1, 2, 3, 4, 5]
        cols = st.columns(len(seats))

        for i, seat in enumerate(seats):
            with cols[i]:
                if st.button(f"{seat}", key=f"seat_{seat}"):
                    st.session_state.seat = seat

        if st.session_state.seat:
            st.success(f"Selected Seat: {st.session_state.seat}")

        st.markdown("---")

        payment = st.selectbox("Payment Mode", ["UPI", "Credit Card", "Debit Card", "Net Banking"])

        if st.button("Confirm Booking"):
            if name and st.session_state.seat:

                conn = get_connection()
                cursor = conn.cursor()

                # Insert passenger
                cursor.execute(
                    "INSERT INTO Passengers (name, age, contact, email) VALUES (%s,%s,%s,%s)",
                    (name, 25, str(random.randint(1000000000,9999999999)), f"{name}@mail.com")
                )

                passenger_id = cursor.lastrowid

                try:
                    cursor.callproc("Book_Ticket", (
                        passenger_id,
                        train_id,
                        st.session_state.seat,
                        str(journey_date),
                        amount,
                        payment
                    ))

                    conn.commit()

                    st.success(f"""
 Booking Confirmed!

Name: {name}
Train: {selected_train["name"]}
From: {source} → {destination}
Seat: {st.session_state.seat}
Date: {journey_date}
Amount: ₹{amount}
Payment: {payment}
""")

                    st.session_state.bookings.append({
                        "name": name,
                        "train": selected_train["name"],
                        "seat": st.session_state.seat,
                        "train id":train_id
                    })

                except Exception as e:
                    st.error(f"Booking Failed: {e}")

                conn.close()
            else:
                st.error("Enter name and select seat")

    else:
        st.warning("No trains available")

# =========================================================
# 📄 MY BOOKINGS
# =========================================================
elif st.session_state.page == "My Bookings":
    st.header(" My Bookings")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            b.booking_id,
            b.train_id,
            p.name,
            t.train_name,
            b.seat_number,
            b.journey_date,
            b.status
        FROM Bookings b
        JOIN Passengers p ON b.passenger_id = p.passenger_id
        JOIN Trains t ON b.train_id = t.train_id
        WHERE b.status != 'Cancelled'
        ORDER BY b.booking_id DESC
    """)

    bookings = cursor.fetchall()
    conn.close()

    if bookings:
        for b in bookings:
            st.info(f"""
Booking ID: {b["booking_id"]}
Train ID: {b["train_id"]}
Name: {b["name"]}
Train: {b["train_name"]}
Seat: {b["seat_number"]}
Date: {b["journey_date"]}
Status: {b["status"]}
""")
    else:
        st.warning("No active bookings")

# =========================================================
# ❌ CANCEL TICKET
# =========================================================
elif st.session_state.page == "Cancel Ticket":
    st.header(" Cancel Ticket")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT booking_id FROM Bookings WHERE status != 'Cancelled'")
    ids = [row[0] for row in cursor.fetchall()]

    if ids:
        booking_id = st.selectbox("Select Booking ID to Cancel", ids)

        if st.button("Cancel Booking"):
            try:
                cursor.callproc("Cancel_Ticket", (booking_id, 100))
                conn.commit()
                st.success(f"Booking {booking_id} cancelled successfully")

            except Exception as e:
                st.error(f"Cancellation Failed: {e}")
    else:
        st.warning("No active bookings available")

    conn.close()

# =========================================================
# 🚆 SEAT MAP
# =========================================================
elif st.session_state.page == "Seat Map":
    st.header(" Seat Map")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            b.booking_id,
            b.seat_number,
            t.train_name,
            p.name
        FROM Bookings b
        JOIN Passengers p ON b.passenger_id = p.passenger_id
        JOIN Trains t ON b.train_id = t.train_id
        WHERE b.status != 'Cancelled'
    """)

    data = cursor.fetchall()

    if data:
        booking_ids = [d["booking_id"] for d in data]
        selected_id = st.selectbox("Select Booking ID", booking_ids)

        selected = next(d for d in data if d["booking_id"] == selected_id)

        st.write(f"Passenger: {selected['name']}")
        st.write(f"Train: {selected['train_name']}")
        st.write(f"Seat: {selected['seat_number']}")

        st.markdown("---")
        st.subheader("Train Layout")

        layout = ["Engine", 1, 2, 3, 4, 5, "Luggage"]
        cols = st.columns(len(layout))

        for i, coach in enumerate(layout):
            with cols[i]:
                if coach == selected["seat_number"]:
                    st.success(f"{coach}")
                else:
                    st.info(f"{coach}")

    else:
        st.warning("No active bookings available")

    conn.close()
