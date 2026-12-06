import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date, time

st.set_page_config(page_title="STRIKEZONE Bowling Arena", page_icon="🎳", layout="wide")

# --- Database Connection Helper ---
def get_connection():
    return mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"]
    )

def run_query(query, params=None, fetch=True):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch:
            return cursor.fetchall()
        conn.commit()
        return True
    finally:
        cursor.close()
        conn.close()

# --- Header ---
st.title("🎳 STRIKEZONE — Bowling Arena Management System")
st.caption("Live Frontend + MySQL Backend Integration")

# --- Navigation Tabs ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Dashboard & Lanes",
    "👤 Customers",
    "📅 Bookings",
    "💳 Payments",
    "🏆 Scores & Leaderboard"
])

# TAB 1: DASHBOARD & LANES

with tab1:
    # Top KPI Metrics
    total_customers = run_query("SELECT COUNT(*) AS cnt FROM CUSTOMER")[0]["cnt"]
    active_lanes = run_query("SELECT COUNT(*) AS cnt FROM LANE WHERE Operational_Status = 'ACTIVE'")[0]["cnt"]
    total_bookings = run_query("SELECT COUNT(*) AS cnt FROM BOOKING")[0]["cnt"]
    total_revenue = run_query("SELECT COALESCE(SUM(Amount), 0) AS rev FROM PAYMENT WHERE Payment_Status = 'SUCCESS'")[0]["rev"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Customers", total_customers)
    c2.metric("Active Lanes", active_lanes)
    c3.metric("Total Bookings", total_bookings)
    c4.metric("Total Revenue (₹)", f"₹{total_revenue:,.2f}")

    st.divider()
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("Bowling Lanes Status")
        lanes_df = pd.DataFrame(run_query("SELECT * FROM LANE ORDER BY Lane_Number"))
        st.dataframe(lanes_df, use_container_width=True, hide_index=True)

    with col_right:
        st.subheader("Update Lane Status")
        if not lanes_df.empty:
            with st.form("update_lane_form"):
                lane_num = st.selectbox("Select Lane Number", lanes_df["Lane_Number"].tolist())
                new_status = st.selectbox("New Status", ["ACTIVE", "MAINTENANCE", "INACTIVE"])
                if st.form_submit_button("Update Status"):
                    run_query(
                        "UPDATE LANE SET Operational_Status = %s WHERE Lane_Number = %s",
                        (new_status, lane_num),
                        fetch=False
                    )
                    st.success(f"Lane {lane_num} updated to {new_status}!")
                    st.rerun()

# TAB 2: CUSTOMERS

with tab2:
    col_form, col_table = st.columns([1, 2])

    with col_form:
        st.subheader("Register New Customer")
        with st.form("add_customer_form", clear_on_submit=True):
            full_name = st.text_input("Full Name*")
            phone = st.text_input("Phone Number* (10 digits)")
            email = st.text_input("Email (optional)")
            if st.form_submit_button("Add Customer"):
                if not full_name.strip() or not phone.strip():
                    st.error("Full Name and Phone are required.")
                else:
                    try:
                        run_query(
                            "INSERT INTO CUSTOMER (Full_Name, Phone, Email) VALUES (%s, %s, %s)",
                            (full_name.strip(), phone.strip(), email.strip() or None),
                            fetch=False
                        )
                        st.success(f"Customer '{full_name}' added to MySQL!")
                        st.rerun()
                    except mysql.connector.Error as err:
                        st.error(f"Database Error: {err.msg}")

    with col_table:
        st.subheader("All Customers")
        cust_df = pd.DataFrame(run_query("SELECT Customer_ID, Full_Name, Phone, Email, Registered_At FROM CUSTOMER ORDER BY Customer_ID DESC"))
        st.dataframe(cust_df, use_container_width=True, hide_index=True)

# TAB 3: BOOKINGS

with tab3:
    customers = run_query("SELECT Customer_ID, Full_Name FROM CUSTOMER ORDER BY Full_Name")
    active_lanes_list = run_query("SELECT Lane_ID, Lane_Number, Lane_Type, Hourly_Rate FROM LANE WHERE Operational_Status = 'ACTIVE' ORDER BY Lane_Number")

    col_book, col_manage = st.columns([1, 2])

    with col_book:
        st.subheader("Create New Booking")
        with st.form("new_booking_form"):
            cust_options = {f"{c['Full_Name']} (ID: {c['Customer_ID']})": c['Customer_ID'] for c in customers}
            lane_options = {f"Lane {l['Lane_Number']} - {l['Lane_Type']} (₹{l['Hourly_Rate']}/hr)": l['Lane_ID'] for l in active_lanes_list}

            selected_cust = st.selectbox("Customer", list(cust_options.keys()))
            selected_lane = st.selectbox("Active Lane", list(lane_options.keys()))
            b_date = st.date_input("Booking Date", value=date.today())
            s_time = st.time_input("Start Time", value=time(17, 0))
            e_time = st.time_input("End Time", value=time(18, 0))
            p_count = st.number_input("Player Count", min_value=1, max_value=8, value=2)

            if st.form_submit_button("Confirm Booking"):
                if e_time <= s_time:
                    st.error("End Time must be later than Start Time.")
                else:
                    lane_id = lane_options[selected_lane]
                    cust_id = cust_options[selected_cust]

                    # Time-overlap check
                    overlap = run_query(
                        """
                        SELECT Booking_ID FROM BOOKING
                        WHERE Lane_ID = %s
                          AND Booking_Date = %s
                          AND Booking_Status IN ('PENDING', 'CONFIRMED')
                          AND Start_Time < %s
                          AND End_Time > %s
                        """,
                        (lane_id, b_date, e_time, s_time)
                    )
                    if overlap:
                        st.error("Time conflict! This lane is already booked during that slot.")
                    else:
                        run_query(
                            """
                            INSERT INTO BOOKING (Customer_ID, Lane_ID, Booking_Date, Start_Time, End_Time, Player_Count, Booking_Status)
                            VALUES (%s, %s, %s, %s, %s, %s, 'CONFIRMED')
                            """,
                            (cust_id, lane_id, b_date, s_time, e_time, p_count),
                            fetch=False
                        )
                        st.success("Booking confirmed and saved to MySQL!")
                        st.rerun()

    with col_manage:
        st.subheader("All Bookings")
        bookings_query = """
            SELECT b.Booking_ID, c.Full_Name AS Customer, l.Lane_Number AS Lane,
                   b.Booking_Date, TIME_FORMAT(b.Start_Time, '%H:%i') AS Start,
                   TIME_FORMAT(b.End_Time, '%H:%i') AS End, b.Player_Count, b.Booking_Status
            FROM BOOKING b
            JOIN CUSTOMER c ON b.Customer_ID = c.Customer_ID
            JOIN LANE l ON b.Lane_ID = l.Lane_ID
            ORDER BY b.Booking_ID DESC
        """
        bookings_df = pd.DataFrame(run_query(bookings_query))
        st.dataframe(bookings_df, use_container_width=True, hide_index=True)

        # Update or Cancel Booking
        if not bookings_df.empty:
            st.markdown("**Update Booking Status**")
            u1, u2, u3 = st.columns([1, 1, 1])
            b_id_edit = u1.selectbox("Booking ID", bookings_df["Booking_ID"].tolist())
            b_new_status = u2.selectbox("Status", ["CONFIRMED", "COMPLETED", "CANCELLED", "PENDING"])
            if u3.button("Save Status", use_container_width=True):
                run_query("UPDATE BOOKING SET Booking_Status = %s WHERE Booking_ID = %s", (b_new_status, b_id_edit), fetch=False)
                st.success(f"Booking #{b_id_edit} updated to {b_new_status}!")
                st.rerun()

# TAB 4: PAYMENTS

with tab4:
    col_pay_form, col_pay_table = st.columns([1, 2])

    all_bookings = run_query(
        """
        SELECT b.Booking_ID, c.Full_Name, b.Booking_Date
        FROM BOOKING b JOIN CUSTOMER c ON b.Customer_ID = c.Customer_ID
        ORDER BY b.Booking_ID DESC
        """
    )

    with col_pay_form:
        st.subheader("Record Payment")
        with st.form("payment_form", clear_on_submit=True):
            b_opts = {f"Booking #{b['Booking_ID']} — {b['Full_Name']} ({b['Booking_Date']})": b['Booking_ID'] for b in all_bookings}
            sel_b = st.selectbox("Select Booking", list(b_opts.keys()))
            amount = st.number_input("Amount (₹)", min_value=50.0, value=500.0, step=50.0)
            method = st.selectbox("Payment Method", ["UPI", "CARD", "CASH"])
            p_status = st.selectbox("Payment Status", ["SUCCESS", "PENDING", "FAILED", "REFUNDED"])

            if st.form_submit_button("Record Payment"):
                run_query(
                    "INSERT INTO PAYMENT (Booking_ID, Amount, Payment_Method, Payment_Status) VALUES (%s, %s, %s, %s)",
                    (b_opts[sel_b], amount, method, p_status),
                    fetch=False
                )
                st.success("Payment recorded in MySQL!")
                st.rerun()

    with col_pay_table:
        st.subheader("Payment History")
        pay_df = pd.DataFrame(run_query(
            """
            SELECT p.Payment_ID, p.Booking_ID, c.Full_Name AS Customer,
                   p.Amount, p.Payment_Method, p.Payment_Status, p.Payment_Date
            FROM PAYMENT p
            JOIN BOOKING b ON p.Booking_ID = b.Booking_ID
            JOIN CUSTOMER c ON b.Customer_ID = c.Customer_ID
            ORDER BY p.Payment_ID DESC
            """
        ))
        st.dataframe(pay_df, use_container_width=True, hide_index=True)

# TAB 5: SCORES & LEADERBOARD

with tab5:
    col_score_form, col_leader = st.columns([1, 2])

    with col_score_form:
        st.subheader("Add Player Score")
        with st.form("score_form", clear_on_submit=True):
            b_opts_s = {f"Booking #{b['Booking_ID']} ({b['Booking_Date']})": b['Booking_ID'] for b in all_bookings}
            c_opts_s = {f"{c['Full_Name']} (ID: {c['Customer_ID']})": c['Customer_ID'] for c in customers}

            sel_bs = st.selectbox("Booking", list(b_opts_s.keys()))
            sel_cs = st.selectbox("Player", list(c_opts_s.keys()))
            score = st.number_input("Final Score (0 - 300)", min_value=0, max_value=300, value=150)
            is_winner = st.checkbox("Mark as Winner")

            if st.form_submit_button("Save Score"):
                try:
                    run_query(
                        "INSERT INTO GAME_SCORE (Booking_ID, Customer_ID, Final_Score, Is_Winner) VALUES (%s, %s, %s, %s)",
                        (b_opts_s[sel_bs], c_opts_s[sel_cs], score, is_winner),
                        fetch=False
                    )
                    st.success("Score saved!")
                    st.rerun()
                except mysql.connector.Error as err:
                    st.error(f"Could not save score (player may already be logged for this booking): {err.msg}")

    with col_leader:
        st.subheader("🏆 Top Scores Leaderboard")
        leader_df = pd.DataFrame(run_query(
            """
            SELECT c.Full_Name AS Player, g.Booking_ID, b.Booking_Date,
                   g.Final_Score, CASE WHEN g.Is_Winner THEN '🏆 Yes' ELSE 'No' END AS Winner
            FROM GAME_SCORE g
            JOIN CUSTOMER c ON g.Customer_ID = c.Customer_ID
            JOIN BOOKING b ON g.Booking_ID = b.Booking_ID
            ORDER BY g.Final_Score DESC
            """
        ))
        st.dataframe(leader_df, use_container_width=True, hide_index=True)