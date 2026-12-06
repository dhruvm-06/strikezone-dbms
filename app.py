import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date, time

st.set_page_config(page_title="StrikeZone | Arena Management", layout="wide")

st.markdown("""
<style>
    .arena-header {
        background-color: #0F172A;
        border-left: 6px solid #E11D48;
        padding: 1.25rem 1.75rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.12);
    }
    .arena-header h1 {
        color: #FFFFFF;
        font-size: 1.65rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: 0.5px;
    }
    .arena-header p {
        color: #94A3B8;
        font-size: 0.88rem;
        margin: 0.2rem 0 0 0;
    }
    .db-pill {
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.3);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .lane-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #10B981;
        border-radius: 8px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    .lane-maint { border-left-color: #F59E0B; }
    .lane-inact { border-left-color: #EF4444; }
    .lane-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.35rem;
    }
    .lane-name {
        font-weight: 700;
        font-size: 0.98rem;
        color: #0F172A;
    }
    .lane-sub {
        font-size: 0.82rem;
        color: #64748B;
        margin: 0;
    }
    .tag {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.3px;
    }
    .tag-active { background: #DCFCE7; color: #166534; }
    .tag-maint  { background: #FEF3C7; color: #92400E; }
    .tag-inact  { background: #FEE2E2; color: #991B1B; }
    .tag-vip    { background: #FEF9C3; color: #854D0E; border: 1px solid #FDE047; margin-left: 4px; }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #0F172A;
        padding: 1rem 1.15rem;
        border-radius: 8px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }
    [data-testid="stMetricLabel"] {
        color: #64748B;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

# Database connection helpers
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

# Header
st.markdown("""
<div class="arena-header">
    <div>
        <h1>STRIKEZONE</h1>
        <p>Bowling Arena Management System &middot; Front-Desk Operations</p>
    </div>
    <span class="db-pill">MySQL Live</span>
</div>
""", unsafe_allow_html=True)

# Navigation tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview & Lanes",
    "Customers",
    "Bookings",
    "Payments",
    "Scores & Leaderboard"
])

# Tab 1: Overview & Lanes
with tab1:
    total_customers = run_query("SELECT COUNT(*) AS cnt FROM CUSTOMER")[0]["cnt"]
    active_lanes = run_query("SELECT COUNT(*) AS cnt FROM LANE WHERE Operational_Status = 'ACTIVE'")[0]["cnt"]
    total_bookings = run_query("SELECT COUNT(*) AS cnt FROM BOOKING")[0]["cnt"]
    total_revenue = run_query("SELECT COALESCE(SUM(Amount), 0) AS rev FROM PAYMENT WHERE Payment_Status = 'SUCCESS'")[0]["rev"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registered Customers", total_customers)
    c2.metric("Active Lanes", f"{active_lanes} / 10")
    c3.metric("Total Bookings", total_bookings)
    c4.metric("Total Revenue", f"₹{total_revenue:,.2f}")

    st.write("")
    st.subheader("Alley Floor — Lane Status")

    lanes = run_query("SELECT * FROM LANE ORDER BY Lane_Number")
    cols = st.columns(5)
    for idx, lane in enumerate(lanes):
        status = lane["Operational_Status"]
        if status == "ACTIVE":
            card_cls, tag_cls = "", "tag-active"
        elif status == "MAINTENANCE":
            card_cls, tag_cls = "lane-maint", "tag-maint"
        else:
            card_cls, tag_cls = "lane-inact", "tag-inact"

        vip_tag = "<span class='tag tag-vip'>VIP</span>" if lane["Lane_Type"] == "VIP" else ""

        with cols[idx % 5]:
            st.markdown(f"""
            <div class="lane-card {card_cls}">
                <div class="lane-top">
                    <span class="lane-name">Lane {lane['Lane_Number']}</span>
                    <span class="tag {tag_cls}">{status}</span>
                </div>
                <p class="lane-sub">{lane['Lane_Type']} &middot; ₹{lane['Hourly_Rate']:.0f}/hr {vip_tag}</p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()
    col_u1, col_u2 = st.columns([1, 2])
    with col_u1:
        st.subheader("Update Lane Status")
        if lanes:
            with st.form("update_lane_form"):
                lane_num = st.selectbox("Lane Number", [l["Lane_Number"] for l in lanes])
                new_status = st.selectbox("Operational Status", ["ACTIVE", "MAINTENANCE", "INACTIVE"])
                if st.form_submit_button("Save Status", type="primary", use_container_width=True):
                    run_query(
                        "UPDATE LANE SET Operational_Status = %s WHERE Lane_Number = %s",
                        (new_status, lane_num),
                        fetch=False
                    )
                    st.success(f"Lane {lane_num} updated to {new_status}.")
                    st.rerun()

    with col_u2:
        st.subheader("Revenue by Lane Type")
        rev_by_type = pd.DataFrame(run_query("""
            SELECT l.Lane_Type, COALESCE(SUM(p.Amount), 0) AS Revenue
            FROM LANE l
            LEFT JOIN BOOKING b ON l.Lane_ID = b.Lane_ID
            LEFT JOIN PAYMENT p ON b.Booking_ID = p.Booking_ID AND p.Payment_Status = 'SUCCESS'
            GROUP BY l.Lane_Type
        """))
        if not rev_by_type.empty:
            rev_by_type["Revenue"] = rev_by_type["Revenue"].astype(float)
            st.bar_chart(rev_by_type.set_index("Lane_Type"), color="#0F172A")

# Tab 2: Customers
with tab2:
    col_form, col_table = st.columns([1, 2])

    with col_form:
        st.subheader("Register Customer")
        with st.form("add_customer_form", clear_on_submit=True):
            full_name = st.text_input("Full Name")
            phone = st.text_input("Phone Number")
            email = st.text_input("Email (optional)")
            if st.form_submit_button("Add Customer", type="primary", use_container_width=True):
                if not full_name.strip() or not phone.strip():
                    st.error("Full Name and Phone Number are required.")
                else:
                    try:
                        run_query(
                            "INSERT INTO CUSTOMER (Full_Name, Phone, Email) VALUES (%s, %s, %s)",
                            (full_name.strip(), phone.strip(), email.strip() or None),
                            fetch=False
                        )
                        st.success(f"Customer '{full_name}' registered.")
                        st.rerun()
                    except mysql.connector.Error as err:
                        st.error(f"Database error: {err.msg}")

    with col_table:
        st.subheader("Customer Directory")
        cust_df = pd.DataFrame(run_query(
            "SELECT Customer_ID, Full_Name, Phone, Email, Registered_At FROM CUSTOMER ORDER BY Customer_ID DESC"
        ))
        st.dataframe(cust_df, use_container_width=True, hide_index=True)

        if not cust_df.empty:
            with st.expander("Edit Customer Details"):
                edit_opts = {f"{row['Full_Name']} (ID: {row['Customer_ID']})": row for _, row in cust_df.iterrows()}
                sel_edit = st.selectbox("Select Customer to Edit", list(edit_opts.keys()))
                curr = edit_opts[sel_edit]

                with st.form("edit_customer_form"):
                    new_name = st.text_input("Full Name", value=curr["Full_Name"])
                    new_phone = st.text_input("Phone Number", value=curr["Phone"])
                    new_email = st.text_input("Email (optional)", value=curr["Email"] or "")
                    if st.form_submit_button("Save Changes", type="primary", use_container_width=True):
                        if not new_name.strip() or not new_phone.strip():
                            st.error("Full Name and Phone Number are required.")
                        else:
                            try:
                                run_query(
                                    "UPDATE CUSTOMER SET Full_Name = %s, Phone = %s, Email = %s WHERE Customer_ID = %s",
                                    (new_name.strip(), new_phone.strip(), new_email.strip() or None, int(curr["Customer_ID"])),
                                    fetch=False
                                )
                                st.success(f"Updated customer #{curr['Customer_ID']}.")
                                st.rerun()
                            except mysql.connector.Error as err:
                                st.error(f"Database error: {err.msg}")

            st.markdown("**Remove Customer**")
            d1, d2 = st.columns([2, 1])
            del_opts = {f"{row['Full_Name']} (ID: {row['Customer_ID']})": row['Customer_ID'] for _, row in cust_df.iterrows()}
            sel_del = d1.selectbox("Select Customer", list(del_opts.keys()), label_visibility="collapsed")
            if d2.button("Delete Customer", use_container_width=True):
                try:
                    run_query("DELETE FROM CUSTOMER WHERE Customer_ID = %s", (del_opts[sel_del],), fetch=False)
                    st.success(f"Deleted {sel_del}.")
                    st.rerun()
                except mysql.connector.Error:
                    st.error("Cannot delete this customer because they have existing bookings (ON DELETE RESTRICT).")

# Tab 3: Bookings
with tab3:
    customers = run_query("SELECT Customer_ID, Full_Name FROM CUSTOMER ORDER BY Full_Name")
    active_lanes_list = run_query("SELECT Lane_ID, Lane_Number, Lane_Type, Hourly_Rate FROM LANE WHERE Operational_Status = 'ACTIVE' ORDER BY Lane_Number")

    col_book, col_manage = st.columns([1, 2])

    with col_book:
        st.subheader("New Booking")
        with st.form("new_booking_form"):
            cust_options = {f"{c['Full_Name']} (ID: {c['Customer_ID']})": c['Customer_ID'] for c in customers}
            lane_options = {f"Lane {l['Lane_Number']} — {l['Lane_Type']} (₹{l['Hourly_Rate']}/hr)": l['Lane_ID'] for l in active_lanes_list}

            selected_cust = st.selectbox("Customer", list(cust_options.keys()))
            selected_lane = st.selectbox("Active Lane", list(lane_options.keys()))
            b_date = st.date_input("Date", value=date.today())
            s_time = st.time_input("Start Time", value=time(17, 0))
            e_time = st.time_input("End Time", value=time(18, 0))
            p_count = st.number_input("Player Count", min_value=1, max_value=8, value=2)

            if st.form_submit_button("Confirm Booking", type="primary", use_container_width=True):
                if e_time <= s_time:
                    st.error("End Time must be later than Start Time.")
                else:
                    lane_id = lane_options[selected_lane]
                    cust_id = cust_options[selected_cust]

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
                        st.error("Time conflict: this lane is already booked for that slot.")
                    else:
                        run_query(
                            """
                            INSERT INTO BOOKING (Customer_ID, Lane_ID, Booking_Date, Start_Time, End_Time, Player_Count, Booking_Status)
                            VALUES (%s, %s, %s, %s, %s, %s, 'CONFIRMED')
                            """,
                            (cust_id, lane_id, b_date, s_time, e_time, p_count),
                            fetch=False
                        )
                        st.success("Booking confirmed.")
                        st.rerun()

    with col_manage:
        st.subheader("Booking Schedule")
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

        if not bookings_df.empty:
            st.markdown("**Update Booking Status**")
            u1, u2, u3 = st.columns([1, 1, 1])
            b_id_edit = u1.selectbox("Booking ID", bookings_df["Booking_ID"].tolist())
            b_new_status = u2.selectbox("Status", ["CONFIRMED", "COMPLETED", "CANCELLED", "PENDING"])
            if u3.button("Update", type="primary", use_container_width=True):
                run_query("UPDATE BOOKING SET Booking_Status = %s WHERE Booking_ID = %s", (b_new_status, b_id_edit), fetch=False)
                st.success(f"Booking #{b_id_edit} updated to {b_new_status}.")
                st.rerun()

# Tab 4: Payments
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
            sel_b = st.selectbox("Booking", list(b_opts.keys()))
            amount = st.number_input("Amount (₹)", min_value=50.0, value=500.0, step=50.0)
            method = st.selectbox("Payment Method", ["UPI", "CARD", "CASH"])
            p_status = st.selectbox("Status", ["SUCCESS", "PENDING", "FAILED", "REFUNDED"])

            if st.form_submit_button("Save Payment", type="primary", use_container_width=True):
                run_query(
                    "INSERT INTO PAYMENT (Booking_ID, Amount, Payment_Method, Payment_Status) VALUES (%s, %s, %s, %s)",
                    (b_opts[sel_b], amount, method, p_status),
                    fetch=False
                )
                st.success("Payment recorded.")
                st.rerun()

    with col_pay_table:
        st.subheader("Payment Ledger")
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

        st.subheader("Revenue by Payment Method")
        method_df = pd.DataFrame(run_query("""
            SELECT Payment_Method, SUM(Amount) AS Total
            FROM PAYMENT WHERE Payment_Status = 'SUCCESS'
            GROUP BY Payment_Method
        """))
        if not method_df.empty:
            method_df["Total"] = method_df["Total"].astype(float)
            st.bar_chart(method_df.set_index("Payment_Method"), color="#E11D48")

# Tab 5: Scores & Leaderboard
with tab5:
    col_score_form, col_leader = st.columns([1, 2])

    with col_score_form:
        st.subheader("Log Player Score")
        with st.form("score_form", clear_on_submit=True):
            b_opts_s = {f"Booking #{b['Booking_ID']} ({b['Booking_Date']})": b['Booking_ID'] for b in all_bookings}
            c_opts_s = {f"{c['Full_Name']} (ID: {c['Customer_ID']})": c['Customer_ID'] for c in customers}

            sel_bs = st.selectbox("Booking", list(b_opts_s.keys()))
            sel_cs = st.selectbox("Player", list(c_opts_s.keys()))
            score = st.number_input("Final Score (0 - 300)", min_value=0, max_value=300, value=150)
            is_winner = st.checkbox("Mark as Winner")

            if st.form_submit_button("Save Score", type="primary", use_container_width=True):
                try:
                    run_query(
                        "INSERT INTO GAME_SCORE (Booking_ID, Customer_ID, Final_Score, Is_Winner) VALUES (%s, %s, %s, %s)",
                        (b_opts_s[sel_bs], c_opts_s[sel_cs], score, is_winner),
                        fetch=False
                    )
                    st.success("Score saved.")
                    st.rerun()
                except mysql.connector.Error as err:
                    st.error(f"Could not save score (player may already be logged for this booking): {err.msg}")

    with col_leader:
        st.subheader("Leaderboard")
        leader_df = pd.DataFrame(run_query(
            """
            SELECT c.Full_Name AS Player, g.Booking_ID, b.Booking_Date,
                   g.Final_Score, CASE WHEN g.Is_Winner THEN 'Yes' ELSE 'No' END AS Winner
            FROM GAME_SCORE g
            JOIN CUSTOMER c ON g.Customer_ID = c.Customer_ID
            JOIN BOOKING b ON g.Booking_ID = b.Booking_ID
            ORDER BY g.Final_Score DESC
            """
        ))
        st.dataframe(leader_df, use_container_width=True, hide_index=True)

        if not leader_df.empty:
            st.subheader("Highest Score per Player")
            chart_df = leader_df.groupby("Player")["Final_Score"].max().sort_values(ascending=False)
            st.bar_chart(chart_df, color="#0284C7")