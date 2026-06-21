from streamlit_calendar import calendar
import streamlit as st
import io
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import plotly.express as px
import os
from streamlit_option_menu import option_menu
from database import *
from auth import *

# ==========================
# CONFIG
# ==========================
st.set_page_config(page_title="Trading SaaS Pro", layout="wide")
st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.stMetric {
    background-color: #1E293B;
    padding: 15px;
    border-radius: 15px;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

</style>
""", unsafe_allow_html=True)
# ==========================
# SESSION
# ==========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# ==========================
# SAFE DATA LOADER
# ==========================
def load_trades(user_id):
    data = get_all_trades(user_id)
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data)


# ==========================
# AI COACH
# ==========================
def ai_coach(text):
    return f"""
🧠 AI Coach Analysis:

✔ Risk control is priority
✔ Avoid overtrading
✔ Wait for confirmation
✔ Improve discipline

📊 Trade Data:
{text}
"""
# ==========================
# LOGIN PAGE
# ==========================

def login_page():

    st.set_page_config(
        page_title="Trading Diary Pro",
        page_icon="🚀",
        layout="centered"
    )


    st.markdown(
        """
        <style>

        .main-title{
            font-size:45px;
            font-weight:700;
            text-align:center;
        }

        .sub{
            text-align:center;
            color:gray;
            font-size:18px;
        }

        .box{
            background:#111827;
            padding:30px;
            border-radius:20px;
            margin-top:20px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


    st.markdown(
        """
        <div class="main-title">
        🚀 Trading Diary Pro
        </div>

        <div class="sub">
        Track Trades • Analyze Performance • Improve Strategy
        </div>
        """,
        unsafe_allow_html=True
    )


    st.write("")


    col1,col2,col3 = st.columns([1,2,1])


    with col2:

        st.markdown(
            '<div class="box">',
            unsafe_allow_html=True
        )


        st.subheader("🔐 Login")


        username = st.text_input(
            "Username"
        )


        password = st.text_input(
            "Password",
            type="password"
        )


        if st.button(
            "Login 🚀",
            use_container_width=True
        ):


            user = verify_user(
                username,
                password
            )


            if user:

                st.session_state.logged_in = True
                st.session_state.username = user[1]
                st.session_state.user_id = user[0]


                st.success(
                    "Login Successful"
                )

                st.rerun()


            else:

                st.error(
                    "Invalid username or password"
                )


        st.divider()


        st.caption(
            "New user? Create an account below"
        )


        new_user = st.text_input(
            "New Username"
        )


        new_pass = st.text_input(
            "New Password",
            type="password",
            key="register_pass"
        )


        if st.button(
            "Create Account",
            use_container_width=True
        ):

            if create_user(
                new_user,
                new_pass
            ):

                st.success(
                    "Account created. Login now."
                )

            else:

                st.error(
                    "Username already exists"
                )


        st.markdown(
            "</div>",
            unsafe_allow_html=True
        )
# ==========================
# PREMIUM SIDEBAR
# ==========================

def sidebar():

    with st.sidebar:


        st.markdown(
            """
            <h1 style="text-align:center;">
            🚀
            </h1>

            <h2 style="text-align:center;">
            Trading Diary Pro
            </h2>

            <p style="text-align:center;color:gray;">
            v1.0 Premium
            </p>
            """,
            unsafe_allow_html=True
        )


        st.divider()


        if "username" in st.session_state:

            st.markdown(
                f"""
                👤 <b>User</b><br>
                {st.session_state.username}
                """,
                unsafe_allow_html=True
            )


        st.divider()



        selected = option_menu(

            "",
            [
                "Dashboard",
                "Trades",
                "Add Trade",
                "Journal",
                "Goals",
                "Playbook",
                "Reports",
                "Calendar",
                "Equity Curve",
                "Emotion Analytics",
                "AI Coach",
                "Trade Replay",
                "Advanced Analytics",
                "Settings"
            ],

            icons=[

                "speedometer2",
                "table",
                "plus-circle",
                "journal",
                "bullseye",
                "book",
                "bar-chart",
                "calendar",
                "graph-up",
                "emoji-smile",
                "robot",
                "arrow-repeat",
                "graph-up-arrow",
                "gear"

            ],

            default_index=0
        )


        st.divider()


        st.caption(
            "© Trading Diary Pro"
        )


        if st.button(
            "🚪 Logout",
            use_container_width=True
        ):

            st.session_state.clear()
            st.rerun()


    return selected
# ==========================
# DASHBOARD
# ==========================
def dashboard():

    st.title(f"📊 Welcome, {st.session_state.username}")

    df = pd.DataFrame(get_all_trades(st.session_state.user_id))

    if df.empty:
        st.info("No trades yet")
        return


    df = df.sort_values("id")


    profit = df["profit_loss"].sum()

    wins = len(df[df["profit_loss"] > 0])
    losses = len(df[df["profit_loss"] < 0])

    win_rate = (wins / len(df)) * 100 if len(df) > 0 else 0


    gross_profit = df[df["profit_loss"] > 0]["profit_loss"].sum()

    gross_loss = abs(
        df[df["profit_loss"] < 0]["profit_loss"].sum()
    )


    profit_factor = (
        gross_profit / gross_loss
        if gross_loss > 0
        else 0
    )


    avg_win = (
        df[df["profit_loss"] > 0]["profit_loss"].mean()
        if wins > 0 else 0
    )


    avg_loss = (
        abs(df[df["profit_loss"] < 0]["profit_loss"].mean())
        if losses > 0 else 0
    )


    drawdown = get_drawdown(
        st.session_state.user_id
    )
    # ======================
    # EXTRA STATS
    # ======================

    total_profit = gross_profit

    total_loss = gross_loss

    total_commission = df["commission"].fillna(0).sum()

    winning_trades = wins

    losing_trades = losses

    # ======================
    # METRICS
    # ======================
 
    c1,c2,c3,c4 = st.columns(4)

    c5,c6,c7,c8,c9 = st.columns(5)


    c1.metric(
    "Net P&L",
    f"${profit:,.2f}"
)

    c2.metric(
    "Trades",
    len(df)
)

    c3.metric(
    "Win Rate",
    f"{win_rate:,.1f}%"
)

    c4.metric(
    "Profit Factor",
    f"{profit_factor:,.2f}"
)

    c5.metric(
    "Avg Win",
    f"${avg_win:,.2f}"
)

    c6.metric(
    "Drawdown",
    f"${drawdown:,.2f}"
)

# NEW
    c7.metric(
    "🟢 Total Profit",
    f"${gross_profit:,.2f}"
)

# NEW
    c8.metric(
    "🔴 Total Loss",
    f"${gross_loss:,.2f}"
)

# NEW
    c9.metric(
    "💸 Commission",
    f"${df['commission'].fillna(0).sum():,.2f}"
)


    

    # ======================
    # EQUITY CURVE
    # ======================
  
    df["equity"] = df["profit_loss"].cumsum()


    fig = px.line(
        df,
        x="id",
        y="equity",
        title="📈 Equity Curve",
        markers=True
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


    # ======================
    # PROFIT LOSS BAR
    # ======================


    fig2 = px.bar(
        df,
        x="id",
        y="profit_loss",
        title="💰 Trade Performance"
    )


    st.plotly_chart(
        fig2,
        use_container_width=True
    )



    st.divider()


    # ======================
    # WIN LOSS
    # ======================

    col1,col2 = st.columns(2)


    with col1:

        pie = pd.DataFrame({
            "Result":["Wins","Losses"],
            "Count":[wins,losses]
        })


        fig3 = px.pie(
            pie,
            names="Result",
            values="Count",
            hole=0.5,
            title="🎯 Win / Loss Ratio"
        )


        st.plotly_chart(
            fig3,
            use_container_width=True
        )


    with col2:

        st.success(
            f"✅ Winning Trades: {wins}"
        )

        st.error(
            f"❌ Losing Trades: {losses}"
        )

        st.info(
            f"📊 Profit Factor: {profit_factor:,.2f}"
        )

        st.warning(
            f"📈 Win Rate: {win_rate:,.2f}%"
        )


    st.divider()


    # ======================
    # RECENT TRADES
    # ======================

    st.subheader("📝 Recent Trades")


    recent = df[
        [
            "trade_date",
            "asset",
            "trade_type",
            "profit_loss"
        ]
    ].tail(10)


    st.dataframe(
        recent,
        use_container_width=True
    )


    st.subheader("📋 Performance Summary")


    summary = pd.DataFrame({

        "Metric":[
            "Total Trades",
            "Wins",
            "Losses",
            "Win Rate",
            "Profit Factor",
            "Average Win",
            "Average Loss"
        ],

        "Value":[
            len(df),
            wins,
            losses,
            round(win_rate,2),
            round(profit_factor,2),
            round(avg_win,2),
            round(avg_loss,2)
        ]

    })


    st.dataframe(
        summary,
        use_container_width=True
    )



# ==========================
# TRADES
# ==========================
def trades_page():

    st.title("📈 My Trades")

    df = load_trades(st.session_state.user_id)

    if df.empty:
        st.info("No trades found")
        return


    cols = st.columns(2)


    for index, (_, trade) in enumerate(df.iterrows()):

        with cols[index % 2]:

            pnl = trade["profit_loss"]

            if pnl > 0:
                card_color = "#0f5132"
                pnl_text = f"🟢 +{pnl}"
            else:
                card_color = "#842029"
                pnl_text = f"🔴 {pnl}"


            st.markdown(
                f"""
                <div style="
                    background:{card_color};
                    padding:12px;
                    border-radius:12px;
                    margin-bottom:10px;
                    color:white;
                ">

                <h4>📌 {trade['asset']}</h4>

                <b>Trade Type:</b> {trade['trade_type']}<br>
                <b>P&L:</b> {pnl_text}<br>
                <b>Date:</b> {trade['trade_date']}<br>

                <b>Entry:</b> {trade['entry_price']:.8f}<br>

                <b>Exit:</b> {trade['exit_price']:.8f}<br>

                <b>Lot Size:</b> {trade['lot_size']}<br>

                <b>🎯 TP Pips:</b> {trade['profit_pips']}<br>

                <b>🛑 SL Pips:</b> {trade['loss_pips']}<br>

                <b>💸 Commission:</b> ${trade['commission']}<br>

                <b>Emotion:</b> {trade.get('emotion','')}<br>

                <b>Setup:</b> {trade.get('setup_name','')}<br>

                <b>Notes:</b> {trade.get('notes','')}

                </div>
                """,
                unsafe_allow_html=True
            )


            
              
              # Screenshot

            if trade["screenshot"]:

               try:

                    st.image(
                    trade["screenshot"]
                )

               except:
                 pass






            # Delete

            if st.button(
                f"🗑 Delete #{trade['id']}",
                key=f"delete_{trade['id']}"
            ):

                delete_trade(
                    trade["id"],
                    st.session_state.user_id
                )

                st.rerun()




# ==========================
# ADD TRADE
# ==========================
def add_trade_page():

    st.title("➕ Add Trade")

    asset = st.text_input("Asset")

    trade_type = st.selectbox(
        "Type",
        ["Buy", "Sell"]
    )

    entry = st.number_input(
    "Entry Price",
    format="%.8f"
)

    exit_price = st.number_input(
    "Exit Price",
    format="%.8f"
)

    lot = st.number_input(
        "Lot Size",
        min_value=0.01,
        value=0.01
    )

    # NEW
    profit_pips = st.number_input(
        "Take Profit Pips",
        value=0.0
    )

    # NEW
    loss_pips = st.number_input(
        "Stop Loss Pips",
        value=0.0
    )

    # NEW
    commission = st.number_input(
        "Commission",
        value=0.0
    )

    emotion = st.selectbox(
        "Emotion",
        [
            "Confident",
            "Fear",
            "FOMO",
            "Greedy",
            "Disciplined"
        ]
    )

    setup_name = st.text_input("Setup Name")

    notes = st.text_area("Notes")

    screenshot = st.file_uploader(
        "Upload Screenshot",
        type=["png", "jpg", "jpeg"]
    )

    if st.button("Save Trade"):

        screenshot_path = ""

        if screenshot is not None:

            os.makedirs("uploads", exist_ok=True)

            screenshot_path = os.path.join(
                "uploads",
                screenshot.name
            )

            with open(screenshot_path, "wb") as f:
                f.write(screenshot.getbuffer())

        add_trade(
            asset,
            trade_type,
            entry,
            exit_price,
            lot,
            profit_pips,
            loss_pips,
            screenshot_path,
            notes,
            commission,
            st.session_state.user_id,
            emotion=emotion,
            setup_name=setup_name
        )

        st.success("✅ Trade Saved Successfully")


# ==========================
# JOURNAL
# ==========================
def journal_page():

    st.title("📔 Journal")

    activity = st.text_area("Activity")
    emotion = st.text_input("Emotion")
    lesson = st.text_area("Lesson")
    rating = st.slider("Rating", 1, 10, 5)


    if st.button("Save Journal"):

        add_journal(
            activity,
            st.session_state.user_id,
            emotion,
            lesson,
            rating
        )

        st.success("Journal Saved ✅")


    st.divider()

    st.subheader("My Journal Entries")


    data = get_all_journal(
        st.session_state.user_id
    )


    if not data:
        st.info("No journal entries yet")
        return


    for row in data:

        st.markdown(
            f"""
            <div style="
            background:#1f1f1f;
            padding:15px;
            border-radius:12px;
            margin-bottom:10px;
            color:white;
            ">

            📅 {row[1]} {row[2]}<br><br>

            <b>Activity:</b> {row[3]}<br>

            <b>Emotion:</b> {row[4]}<br>

            <b>Lesson:</b> {row[5]}<br>

            ⭐ Rating: {row[6]}

            </div>
            """,
            unsafe_allow_html=True
        )

# ==========================
# GOALS
# ==========================
def goals_page():

    st.title("🎯 Goals")


    goal = st.text_input("Goal")

    target = st.number_input(
        "Target",
        min_value=0.0
    )

    year = st.selectbox(
        "Year",
        ["2026","2027","2028"]
    )


    if st.button("Add Goal"):

        add_goal(
            goal,
            target,
            year,
            st.session_state.user_id
        )

        st.success("Goal Added ✅")


    st.divider()

    st.subheader("My Goals")


    goals = get_goals(
        st.session_state.user_id
    )


    if not goals:
        st.info("No goals yet")
        return


    for g in goals:

        st.markdown(
            f"""
            <div style="
            background:#1f1f1f;
            padding:15px;
            border-radius:12px;
            margin-bottom:10px;
            color:white;
            ">

            🎯 <b>{g[1]}</b><br>

            Target: {g[2]}<br>

            Progress: {g[3]}<br>

            Deadline: {g[4]}<br>

            Status: {g[5]}

            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================
# PLAYBOOK
# ==========================
def playbook_page():

    st.title("📘 Playbook")

    name = st.text_input("Setup")
    rules = st.text_area("Rules")

    if st.button("Save"):

        if name.strip() == "":
            st.error("Please enter setup name")

        elif rules.strip() == "":
            st.error("Please enter rules")

        else:
            try:
                add_playbook(
                    name,
                    rules,
                    "",
                    "",
                    "",
                    "",
                    st.session_state.user_id
                )

                st.success("Playbook Saved ✅")

            except Exception as e:
                st.error(f"Error: {e}")


# ==========================
# CALENDAR (FIXED)
# ==========================
def calendar_page():

    st.title("📅 Trading Calendar")


    trades = get_all_trades(
        st.session_state.user_id
    )


    if not trades:
        st.info("No trades found")
        return


    events = []


    for t in trades:

        pnl = t["profit_loss"]

        if pnl >= 0:
            color = "green"
        else:
            color = "red"


        events.append({

            "title": f"${pnl:.2f}",

            "start": t["trade_date"],

            "backgroundColor": color,

            "borderColor": color,

            "extendedProps": {

                "asset": t["asset"],

                "type": t["trade_type"],

                "entry": t["entry_price"],

                "exit": t["exit_price"]

            }

        })



    calendar_options = {

        "editable": False,

        "selectable": True,

        "initialView": "dayGridMonth"

    }


    calendar(

        events=events,

        options=calendar_options,

        key="trade_calendar"

    )


    st.divider()


    st.subheader("📊 Daily Trades")


    df = pd.DataFrame(trades)

    df["trade_date"] = pd.to_datetime(
        df["trade_date"]
    )


    for date, day in df.groupby("trade_date"):


        total = day["profit_loss"].sum()


        if total >= 0:
            pnl_color = "green"
        else:
            pnl_color = "red"


        st.markdown(
            f"""
            <div style="
            background:#1f1f1f;
            padding:15px;
            border-radius:12px;
            margin-bottom:12px;
            color:white;
            ">

            <h3>📅 {date.date()}</h3>

            <h2 style="color:{pnl_color}">
            ${total:.2f}
            </h2>

            """,
            unsafe_allow_html=True
        )


        for _, trade in day.iterrows():

            p = trade["profit_loss"]


            if p >= 0:
                c = "🟢"
            else:
                c = "🔴"


            st.write(
                f"{c} {trade['asset']} | {trade['trade_type']} | ${p:.2f}"
            )


        st.markdown(
            "</div>",
            unsafe_allow_html=True
        )


# ==========================
# EQUITY CURVE (FIXED)
# ==========================
def equity_curve():

    st.title("📈 Equity Curve")

    df = load_trades(st.session_state.user_id)

    if df.empty:
        st.info("No data")
        return

    df = df.sort_values("id")
    df["equity"] = df["profit_loss"].cumsum()

    st.line_chart(df["equity"])


# ==========================
# EMOTION ANALYTICS (FIXED)
# ==========================
def emotion_page():

    st.title("🧠 Emotion Analytics")

    df = load_trades(st.session_state.user_id)

    if df.empty:
        st.info("No data")
        return

    emotion = df.groupby("emotion")["profit_loss"].sum()

    st.bar_chart(emotion)


# ==========================
# AI COACH
# ==========================
def ai_page():

    st.title("🤖 AI Coach")

    text = st.text_area("Paste trade")

    if st.button("Analyze"):
        st.write(ai_coach(text))


# ==========================
# TRADE REPLAY
# ==========================
def replay_page():

    st.title("🔁 Trade Replay")

    df = load_trades(st.session_state.user_id)

    if df.empty:
        st.info("No data")
        return

    trade = st.selectbox("Trade", df["id"])

    st.dataframe(df[df["id"] == trade])

# ==========================
# ADVANCED ANALYTICS
# ==========================

def advanced_page():

    st.title("📊 Advanced Analytics")


    df = load_trades(
        st.session_state.user_id
    )


    if df.empty:
        st.info("No data")
        return


    pnl = df["profit_loss"]


    col1,col2,col3,col4 = st.columns(4)


    col1.metric(
        "Average",
        f"${pnl.mean():.2f}"
    )

    col2.metric(
        "Best",
        f"${pnl.max():.2f}"
    )

    col3.metric(
        "Worst",
        f"${pnl.min():.2f}"
    )

    col4.metric(
        "Win Rate",
        f"{len(pnl[pnl > 0]) / len(pnl) * 100:.2f}%"
    )


    st.divider()


    # ======================
    # EXPORT CENTER
    # ======================

    st.subheader("📤 Export Center")


    trades = get_all_trades(
        st.session_state.user_id
    )


    if trades:

        export_df = pd.DataFrame(trades)


        csv = export_df.to_csv(index=False)


        st.download_button(
            "⬇️ Download CSV",
            csv,
            "trades.csv",
            "text/csv"
        )


        excel = io.BytesIO()


        with pd.ExcelWriter(
            excel,
            engine="openpyxl"
        ) as writer:

            export_df.to_excel(
                writer,
                index=False,
                sheet_name="Trades"
            )


        st.download_button(
            "📗 Download Excel",
            excel.getvalue(),
            "trades.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )


        pdf = io.BytesIO()


        doc = SimpleDocTemplate(pdf)

        styles = getSampleStyleSheet()

        content=[]


        stats = get_stats(
            st.session_state.user_id
        )


        content.append(
            Paragraph(
                "Trading Diary Report",
                styles["Title"]
            )
        )


        text=f"""
        Total Trades: {stats['total_trades']}<br/>
        Profit: ${stats['profit']}<br/>
        Win Rate: {stats['win_rate']}%<br/>
        Wins: {stats['wins']}<br/>
        Losses: {stats['losses']}
        """


        content.append(
            Paragraph(
                text,
                styles["Normal"]
            )
        )


        doc.build(content)


        st.download_button(
            "📄 Download PDF",
            pdf.getvalue(),
            "trading_report.pdf",
            "application/pdf"
        )


    else:

        st.info("No data available")
#report page
def reports_page():

    st.title("📊 Reports")

    trades = get_all_trades(st.session_state.user_id)

    if len(trades) == 0:
        st.info("No trades available for report")
        return

    df = pd.DataFrame(trades)

    stats = get_stats(st.session_state.user_id)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Trades", stats["total_trades"])
    col2.metric("Profit", stats["profit"])
    col3.metric("Win Rate", f"{stats['win_rate']}%")
    col4.metric("Profit Factor", get_profit_factor(st.session_state.user_id))

    st.subheader("📈 Performance")

    df["trade_no"] = range(1, len(df)+1)

    fig = px.line(
        df,
        x="trade_no",
        y="profit_loss",
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Trade History")

    st.dataframe(df)

    csv = df.to_csv(index=False)

    st.download_button(
        "⬇️ Download CSV",
        csv,
        "report.csv",
        "text/csv"
    )
# ==========================
# SETTINGS PAGE
# ==========================

def settings_page():

    st.title("⚙️ Settings")


    st.subheader("👤 Profile")


    st.info(
        f"Username: {st.session_state.username}"
    )


    st.divider()


    # ======================
    # CHANGE PASSWORD
    # ======================

    st.subheader("🔐 Change Password")


    old_pass = st.text_input(
        "Old Password",
        type="password"
    )


    new_pass = st.text_input(
        "New Password",
        type="password"
    )


    if st.button("Update Password"):

        user = verify_user(
            st.session_state.username,
            old_pass
        )


        if user:

            conn = get_connection()

            cur = conn.cursor()


            cur.execute(
                """
                UPDATE users
                SET password=?
                WHERE id=?
                """,
                (
                    hash_password(new_pass),
                    st.session_state.user_id
                )
            )


            conn.commit()
            conn.close()


            st.success(
                "Password Updated ✅"
            )

        else:

            st.error(
                "Old password incorrect"
            )


    st.divider()


    # ======================
    # BACKUP
    # ======================

    st.subheader("💾 Database Backup")


    if st.button("Create Backup"):


        file = backup_database()


        if file:

            with open(file,"rb") as f:

                st.download_button(
                    "⬇️ Download Backup",
                    f,
                    file_name=file
                )

            st.success(
                "Backup Created"
            )


    st.divider()


    # ======================
    # APP INFO
    # ======================

    st.subheader("🚀 Trading Diary Pro")


    st.write(
        """
        Version: 1.0

        Features:
        - Trade Journal
        - Analytics
        - Calendar
        - Reports
        - Export Center
        - Goals
        """
    )
# ==========================
# MAIN
# ==========================
def main():

    if not st.session_state.logged_in:
        login_page()
    else:
        page = sidebar()

        if page == "Dashboard":
            dashboard()
        elif page == "Trades":
            trades_page()
        elif page == "Add Trade":
            add_trade_page()
        elif page == "Journal":
            journal_page()
        elif page == "Goals":
            goals_page()
        elif page == "Playbook":
            playbook_page()
        elif page == "Reports":
            reports_page()
        elif page == "Calendar":
            calendar_page()
        elif page == "Equity Curve":
            equity_curve()
        elif page == "Emotion Analytics":
            emotion_page()
        elif page == "AI Coach":
            ai_page()
        elif page == "Trade Replay":
            replay_page()
        elif page == "Advanced Analytics":
            advanced_page()
        elif page == "Settings":
            settings_page()

if __name__ == "__main__":
    main()