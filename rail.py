import streamlit as st
from style import apply_styles
import mysql.connector
import datetime
import random

# ---------------- DB CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="pass@bhagya",
        database="RailwayDB"
    )

# ---------------- UI SETUP ----------------
st.set_page_config(layout="wide")
apply_styles()

if "page" not in st.session_state:
    st.session_state.page = "Search Train"

# ---------------- HEADER ----------------
st.markdown("<h1>🚆 RailConnect</h1>", unsafe_allow_html=True)
st.markdown("<p>Connecting Every Journey</p>", unsafe_allow_html=True)
st.markdown("---")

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

# ---------------- FETCH TRAINS ----------------
def get_trains():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Trains")
    data = cursor.fetchall()
    conn.close()
    return data

trains_data = get_trains()
stations = list(set([t["source"] for t in trains_data] + [t["destination"] for t in trains_data]))
stations.sort()

# ---------------- SEARCH TRAIN ----------------
if st.session_state.page == "Search Train":
    st.header("🔍 Search Train")

    col1, col2 = st.columns(2)

    with col1:
        source = st.selectbox("FROM", stations)

    with col2:
        destination = st.selectbox("TO", stations)

    st.date_input("JOURNEY DATE")
    st.markdown("---")

    if st.button("Search"):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM Trains WHERE source=%s AND destination=%s",
            (source, destination)
        )

        results = cursor.fetchall()
        conn.close()

        if results:
            for t in results:
                st.success(f"🚆 {t['train_name']} | {t['departure_time']}")
        else:
            st.error("No trains found!")

# ---------------- BOOK TICKETS ----------------
elif st.session_state.page == "Book Tickets":
    st.header("🎟️ Book Tickets")

    name = st.text_input("Enter Name")

    col1, col2 = st.columns(2)
    with col1:
        source = st.selectbox("From", stations)
    with col2:
        destination = st.selectbox("To", stations)

    journey_date = st.date_input("Journey Date", datetime.date(2025, 6, 1))

    filtered_trains = [
        t for t in trains_data if t["source"] == source and t["destination"] == destination
    ]

    if filtered_trains:
        selected_train = st.selectbox(
            "Available Trains",
            filtered_trains,
            format_func=lambda t: f"{t['train_id']} - {t['train_name']}"
        )

        st.success("Ticket Price: ₹800")
        payment = st.selectbox("Payment Mode", ["UPI", "Card", "Net Banking"])

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT seat_number FROM Seats
            WHERE train_id = %s AND journey_date = %s AND is_available = TRUE
        """, (selected_train["train_id"], str(journey_date)))

        seats = cursor.fetchall()

        if seats:
            seat_options = [s[0] for s in seats]
            selected_seat = st.selectbox("Select Seat", seat_options)

            if st.button("Confirm Booking"):
                contact = str(random.randint(1000000000, 9999999999))
                email = f"{name}{random.randint(1,999)}@mail.com"

                cursor.execute(
                    "INSERT INTO Passengers (name, age, contact, email) VALUES (%s, %s, %s, %s)",
                    (name, 25, contact, email)
                )
                passenger_id = cursor.lastrowid

                cursor.callproc("Book_Ticket", (
                    passenger_id,
                    selected_train["train_id"],
                    selected_seat,
                    str(journey_date),
                    800,
                    payment
                ))

                conn.commit()
                st.success("Booking Confirmed ✅")
        else:
            st.error("No seats available ❌")

        conn.close()

# ---------------- MY BOOKINGS ----------------
elif st.session_state.page == "My Bookings":
    st.header("📖 My Bookings")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT b.booking_id, p.name, t.train_name,
            t.source, t.destination,
            b.seat_number, b.journey_date, b.status,
            c.refund_amount
        FROM Bookings b
        JOIN Passengers p ON b.passenger_id = p.passenger_id
        JOIN Trains t ON b.train_id = t.train_id
        LEFT JOIN Cancellations c ON b.booking_id = c.booking_id
        ORDER BY b.booking_id DESC
    """)

    data = cursor.fetchall()
    conn.close()

    if data:
        for row in data:
            col1, col2 = st.columns([4,1])

            with col1:
                st.markdown(f"""
                🚆 **{row['train_name']}**  
                👤 {row['name']}  
                📍 {row['source']} ➝ {row['destination']}  
                💺 Seat: {row['seat_number']}  
                📅 {row['journey_date']}  
                📌 {row['status']}  
                🆔 {row['booking_id']}
                """)

                if row['status'] == "Cancelled":
                    st.write(f"💰 Refund: ₹{row['refund_amount']}")

            with col2:
                if row['status'] == "Confirmed":
                    if st.button("Cancel", key=f"cancel_{row['booking_id']}"):
                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.callproc("Cancel_Ticket", (row['booking_id'], 500))
                        conn.commit()
                        conn.close()

                        st.success("Cancelled ✅")
                        st.rerun()

            st.markdown("---")
    else:
        st.info("No bookings found")

# ---------------- CANCEL PAGE ----------------
elif st.session_state.page == "Cancel Ticket":
    st.header("❌ Cancel Ticket")

    booking_id = st.number_input("Enter Booking ID", min_value=1)

    if st.button("Cancel Now"):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM Cancellations WHERE booking_id = %s", (booking_id,))
            existing = cursor.fetchone()

            if existing:
                st.warning("⚠️ This ticket is already cancelled!")
            else:
                cursor.callproc("Cancel_Ticket", (booking_id, 500))
                conn.commit()
                st.success("Ticket Cancelled ✅")

        except Exception as e:
            st.error(f"Error: {e}")

        finally:
            conn.close()

# ---------------- SEAT MAP ----------------
elif st.session_state.page == "Seat Map":
    st.header("🪑 Seat Map")

    train_id = st.number_input("Enter Train ID", min_value=1)
    journey_date = st.date_input("Journey Date", datetime.date(2025,6,1))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT seat_number, is_available
        FROM Seats
        WHERE train_id = %s AND journey_date = %s
    """, (train_id, str(journey_date)))

    seats = cursor.fetchall()
    conn.close()

    if seats:
        for seat in seats:
            if seat[1]:
                st.success(f"Seat {seat[0]} → Available")
            else:
                st.error(f"Seat {seat[0]} → Booked")
    else:
        st.warning("No seats found")

# ---------------- DB STATUS ----------------
try:
    conn = get_connection()
    st.write("✅ Database Connected Successfully")
except Exception as e:
    st.write("❌ Connection Error:", e)