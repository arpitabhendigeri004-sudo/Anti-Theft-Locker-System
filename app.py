import streamlit as st
import sqlite3
import hashlib
import csv
import io
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Anti-Theft Locker System",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CONFIGURATION
# ============================================================

CORRECT_PASSWORD = "1234"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

MAX_ATTEMPTS = 3
UNLOCK_DURATION = 10

DATABASE_NAME = "locker_security.db"

# ============================================================
# AUTO REFRESH
# ============================================================

st_autorefresh(
    interval=1000,
    key="system_refresh"
)

# ============================================================
# DATABASE
# ============================================================

def get_connection():
    return sqlite3.connect(
        DATABASE_NAME,
        check_same_thread=False
    )


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
CREATE TABLE IF NOT EXISTS security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    event TEXT NOT NULL,
    result TEXT NOT NULL,
    level TEXT NOT NULL
)
""")

    connection.commit()
    connection.close()


initialize_database()


def save_event(event, result, level="INFO"):
    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
INSERT INTO security_events
(timestamp, event, result, level)
VALUES (?, ?, ?, ?)
""",
        (
            timestamp,
            event,
            result,
            level
        )
    )

    connection.commit()
    connection.close()


def get_events():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
SELECT timestamp, event, result, level
FROM security_events
ORDER BY id DESC
LIMIT 100
""")

    rows = cursor.fetchall()
    connection.close()

    return rows


def get_event_count():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM security_events"
    )

    count = cursor.fetchone()[0]

    connection.close()

    return count


def clear_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM security_events"
    )

    connection.commit()
    connection.close()


# ============================================================
# PASSWORD HASHING
# ============================================================

def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()


ADMIN_PASSWORD_HASH = hash_password(
    ADMIN_PASSWORD
)

# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "logged_in": False,
    "locker_unlocked": False,
    "alarm": False,
    "lockout": False,
    "attempts": 0,
    "password": "",
    "unlock_timestamp": None,
    "successful": 0,
    "failed": 0,
    "total_attempts": 0,
    "message": "System ready. Enter your password.",
    "message_type": "info"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# ADMIN LOGIN
# ============================================================

def login(username, password):

    password_hash = hash_password(password)

    if (
        username == ADMIN_USERNAME
        and password_hash == ADMIN_PASSWORD_HASH
    ):

        st.session_state.logged_in = True

        save_event(
            "Admin Authentication",
            "Administrator Login Successful",
            "SUCCESS"
        )

        return True

    save_event(
        "Admin Authentication",
        "Administrator Login Failed",
        "FAILED"
    )

    return False


# ============================================================
# LOCKER FUNCTIONS
# ============================================================

def unlock_locker():

    st.session_state.locker_unlocked = True
    st.session_state.alarm = False
    st.session_state.lockout = False

    st.session_state.unlock_timestamp = (
        datetime.now().timestamp()
    )

    st.session_state.attempts = 0
    st.session_state.successful += 1

    st.session_state.message = (
        "ACCESS GRANTED — Locker unlocked."
    )

    st.session_state.message_type = "success"

    save_event(
        "Locker Authentication",
        "Access Granted",
        "SUCCESS"
    )


def lock_locker():

    st.session_state.locker_unlocked = False
    st.session_state.unlock_timestamp = None

    st.session_state.message = (
        "Locker automatically locked."
    )

    st.session_state.message_type = "info"

    save_event(
        "Locker Control",
        "Automatic Lock Activated",
        "INFO"
    )


def manual_lock():

    st.session_state.locker_unlocked = False
    st.session_state.unlock_timestamp = None

    st.session_state.message = (
        "Locker manually locked."
    )

    st.session_state.message_type = "info"

    save_event(
        "Locker Control",
        "Manual Lock",
        "INFO"
    )


def activate_alarm():

    st.session_state.alarm = True
    st.session_state.lockout = True
    st.session_state.locker_unlocked = False

    st.session_state.message = (
        "SECURITY ALERT — Too many failed attempts!"
    )

    st.session_state.message_type = "error"

    save_event(
        "Security System",
        "ALARM ACTIVATED",
        "ALARM"
    )


def reset_alarm():

    st.session_state.alarm = False
    st.session_state.lockout = False
    st.session_state.attempts = 0

    st.session_state.message = (
        "Security alarm reset successfully."
    )

    st.session_state.message_type = "success"

    save_event(
        "Security System",
        "Alarm Reset",
        "INFO"
    )


# ============================================================
# KEYPAD
# ============================================================

def add_digit(digit):

    if not st.session_state.lockout:

        if len(st.session_state.password) < 8:
            st.session_state.password += digit


def clear_password():

    st.session_state.password = ""

    st.session_state.message = (
        "Password cleared."
    )

    st.session_state.message_type = "info"


def verify_password():

    if st.session_state.lockout:

        st.session_state.message = (
            "System locked. Reset the alarm first."
        )

        st.session_state.message_type = "error"

        return

    if not st.session_state.password:

        st.session_state.message = (
            "Please enter a password."
        )

        st.session_state.message_type = "warning"

        return

    st.session_state.total_attempts += 1

    if st.session_state.password == CORRECT_PASSWORD:

        unlock_locker()

    else:

        st.session_state.attempts += 1
        st.session_state.failed += 1

        save_event(
            "Locker Authentication",
            "Access Denied",
            "FAILED"
        )

        remaining = (
            MAX_ATTEMPTS
            - st.session_state.attempts
        )

        if remaining <= 0:

            activate_alarm()

        else:

            st.session_state.message = (
                f"Access denied. "
                f"{remaining} attempt(s) remaining."
            )

            st.session_state.message_type = "error"

    st.session_state.password = ""


# ============================================================
# AUTO LOCK
# ============================================================

if (
    st.session_state.locker_unlocked
    and st.session_state.unlock_timestamp is not None
):

    elapsed = (
        datetime.now().timestamp()
        - st.session_state.unlock_timestamp
    )

    if elapsed >= UNLOCK_DURATION:
        lock_locker()


# ============================================================
# LOGIN PAGE
# ============================================================

if not st.session_state.logged_in:

    st.markdown(
        """
<style>
.login-box {
    max-width: 520px;
    margin: 80px auto;
    padding: 40px;
    background: white;
    border-radius: 22px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 15px 40px rgba(0,0,0,0.08);
}

.login-title {
    text-align: center;
    font-size: 34px;
    font-weight: 800;
    color: #1e3a8a;
}

.login-subtitle {
    text-align: center;
    color: #64748b;
    margin-bottom: 30px;
}
</style>
""",
        unsafe_allow_html=True
    )

    st.markdown(
        """
<div class="login-box">
<div class="login-title">🔐 Locker Security</div>
<div class="login-subtitle">
Administrator Authentication Portal
</div>
</div>
""",
        unsafe_allow_html=True
    )

    username = st.text_input("👤 Username")

    password = st.text_input(
        "🔑 Password",
        type="password"
    )

    if st.button(
        "🔓 Login",
        use_container_width=True,
        type="primary"
    ):

        if login(username, password):

            st.success("Login successful.")
            st.rerun()

        else:

            st.error(
                "Invalid username or password."
            )

    st.info(
        "Demo credentials: admin / admin123"
    )

    st.stop()


# ============================================================
# CSS
# ============================================================

st.markdown(
    """
<style>

.main {
    background-color: #f4f7fb;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

.hero {
    background: linear-gradient(
        135deg,
        #0f172a,
        #1e3a8a
    );

    padding: 30px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 10px 30px rgba(15,23,42,0.15);
}

.hero-title {
    font-size: 38px;
    font-weight: 800;
}

.hero-subtitle {
    font-size: 16px;
    color: #cbd5e1;
}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    """
<div class="hero">
<div class="hero-title">🔐 ANTI-THEFT LOCKER SYSTEM</div>
<div class="hero-subtitle">
Virtual Embedded Security & Access Control Platform
</div>
</div>
""",
    unsafe_allow_html=True
)


# ============================================================
# STATUS
# ============================================================

if st.session_state.alarm:

    st.error(
        "🚨 SECURITY ALARM ACTIVE"
    )

elif st.session_state.locker_unlocked:

    st.success(
        "🔓 LOCKER UNLOCKED"
    )

else:

    st.error(
        "🔒 LOCKER LOCKED"
    )


# ============================================================
# DATABASE DATA
# ============================================================

database_events = get_events()
total_database_events = get_event_count()


# ============================================================
# TOP METRICS
# ============================================================

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Current Session Attempts",
        st.session_state.total_attempts
    )

with c2:
    st.metric(
        "Successful Access",
        st.session_state.successful
    )

with c3:
    st.metric(
        "Failed Access",
        st.session_state.failed
    )

with c4:
    st.metric(
        "Stored Security Events",
        total_database_events
    )


st.write("")


# ============================================================
# MAIN AREA
# ============================================================

left, center, right = st.columns(
    [1, 1.25, 1]
)


# ============================================================
# LOCKER MONITORING
# ============================================================

with left:

    st.subheader("🔒 Locker Monitoring")

    if st.session_state.locker_unlocked:

        st.success(
            "Locker is currently UNLOCKED."
        )

        elapsed = (
            datetime.now().timestamp()
            - st.session_state.unlock_timestamp
        )

        remaining = max(
            0,
            UNLOCK_DURATION - int(elapsed)
        )

        st.metric(
            "Auto-Lock Countdown",
            f"{remaining}s"
        )

        st.progress(
            remaining / UNLOCK_DURATION
        )

    else:

        st.error(
            "Locker is currently LOCKED."
        )

    st.subheader("🛡️ Security Protection")

    st.write(
        f"Failed Attempts: "
        f"**{st.session_state.attempts}/{MAX_ATTEMPTS}**"
    )

    if st.session_state.alarm:

        st.error(
            "Intrusion protection activated."
        )

    else:

        st.success(
            "Protection system normal."
        )


# ============================================================
# VIRTUAL KEYPAD
# ============================================================

with center:

    st.subheader("⌨️ Virtual Access Keypad")

    masked_password = (
        "*" * len(
            st.session_state.password
        )
    )

    st.text_input(
        "Password",
        value=masked_password,
        disabled=True,
        placeholder="Enter password"
    )

    keypad = [
        ["1", "2", "3"],
        ["4", "5", "6"],
        ["7", "8", "9"],
        ["*", "0", "#"]
    ]

    for row_index, row in enumerate(keypad):

        cols = st.columns(3)

        for col_index, key in enumerate(row):

            with cols[col_index]:

                if st.button(
                    key,
                    key=f"key_{row_index}_{col_index}",
                    use_container_width=True
                ):

                    if key == "*":

                        clear_password()

                    elif key == "#":

                        verify_password()

                    else:

                        add_digit(key)

                    st.rerun()

    st.write("")

    enter_col, clear_col = st.columns(2)

    with enter_col:

        if st.button(
            "🔓 ENTER",
            use_container_width=True,
            type="primary"
        ):

            verify_password()
            st.rerun()

    with clear_col:

        if st.button(
            "✖ CLEAR",
            use_container_width=True
        ):

            clear_password()
            st.rerun()

    st.write("")

    if st.session_state.message_type == "success":

        st.success(
            st.session_state.message
        )

    elif st.session_state.message_type == "error":

        st.error(
            st.session_state.message
        )

    elif st.session_state.message_type == "warning":

        st.warning(
            st.session_state.message
        )

    else:

        st.info(
            st.session_state.message
        )


# ============================================================
# SECURITY CENTER
# ============================================================

with right:

    st.subheader("📊 Security Center")

    if st.session_state.total_attempts > 0:

        success_rate = (
            st.session_state.successful
            / st.session_state.total_attempts
        ) * 100

    else:

        success_rate = 0

    st.metric(
        "Session Success Rate",
        f"{success_rate:.1f}%"
    )

    st.metric(
        "Current Failed Attempts",
        f"{st.session_state.attempts}/{MAX_ATTEMPTS}"
    )

    if st.session_state.alarm:

        st.error(
            "🚨 INTRUSION DETECTED"
        )

    else:

        st.success(
            "🟢 SECURITY NORMAL"
        )

    if st.session_state.alarm:

        score = 20

    elif st.session_state.failed == 0:

        score = 100

    else:

        score = max(
            40,
            100 - st.session_state.failed * 15
        )

    st.write("Security Score")

    st.progress(
        score / 100
    )

    st.write(
        f"**{score}/100**"
    )


# ============================================================
# EVENT TIMELINE
# ============================================================

st.divider()

st.subheader("📋 Security Event Timeline")

if database_events:

    for row in database_events[:15]:

        timestamp, event, result, level = row

        if level == "SUCCESS":
            icon = "🟢"

        elif level == "FAILED":
            icon = "🔴"

        elif level == "ALARM":
            icon = "🚨"

        else:
            icon = "🔵"

        st.write(
            f"{icon} **{timestamp}** — "
            f"**{event}** → {result}"
        )

else:

    st.info(
        "No security events recorded."
    )


# ============================================================
# SECURITY ANALYTICS
# ============================================================

st.divider()

st.subheader("📈 Security Analytics")

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
SELECT COUNT(*)
FROM security_events
WHERE level = 'SUCCESS'
""")

success_events = cursor.fetchone()[0]

cursor.execute("""
SELECT COUNT(*)
FROM security_events
WHERE level = 'FAILED'
""")

failed_events = cursor.fetchone()[0]

cursor.execute("""
SELECT COUNT(*)
FROM security_events
WHERE level = 'ALARM'
""")

alarm_events = cursor.fetchone()[0]

cursor.execute("""
SELECT COUNT(*)
FROM security_events
WHERE event = 'Admin Authentication'
AND result = 'Administrator Login Successful'
""")

admin_logins = cursor.fetchone()[0]

connection.close()


a1, a2, a3, a4 = st.columns(4)

with a1:
    st.metric(
        "Successful Events",
        success_events
    )

with a2:
    st.metric(
        "Failed Events",
        failed_events
    )

with a3:
    st.metric(
        "Alarm Events",
        alarm_events
    )

with a4:
    st.metric(
        "Admin Logins",
        admin_logins
    )


# ============================================================
# EVENT DISTRIBUTION
# ============================================================

st.markdown("### Event Distribution")

total_events = (
    success_events
    + failed_events
    + alarm_events
)

if total_events > 0:

    success_percent = (
        success_events / total_events
    ) * 100

    failed_percent = (
        failed_events / total_events
    ) * 100

    alarm_percent = (
        alarm_events / total_events
    ) * 100

else:

    success_percent = 0
    failed_percent = 0
    alarm_percent = 0


st.write(
    f"🟢 Successful Events — "
    f"{success_events} "
    f"({success_percent:.1f}%)"
)

st.progress(
    success_percent / 100
)

st.write(
    f"🔴 Failed Events — "
    f"{failed_events} "
    f"({failed_percent:.1f}%)"
)

st.progress(
    failed_percent / 100
)

st.write(
    f"🚨 Alarm Events — "
    f"{alarm_events} "
    f"({alarm_percent:.1f}%)"
)

st.progress(
    alarm_percent / 100
)


# ============================================================
# RISK ASSESSMENT
# ============================================================

st.subheader("🛡️ Current Risk Assessment")

if alarm_events >= 3:

    risk = "HIGH"

    risk_message = (
        "Multiple alarm events detected."
    )

elif alarm_events > 0 or failed_events >= 3:

    risk = "MEDIUM"

    risk_message = (
        "Suspicious authentication activity detected."
    )

else:

    risk = "LOW"

    risk_message = (
        "No significant security activity detected."
    )


if risk == "HIGH":

    st.error(
        f"🔴 Risk Level: **{risk}** — "
        f"{risk_message}"
    )

elif risk == "MEDIUM":

    st.warning(
        f"🟠 Risk Level: **{risk}** — "
        f"{risk_message}"
    )

else:

    st.success(
        f"🟢 Risk Level: **{risk}** — "
        f"{risk_message}"
    )


# ============================================================
# DOWNLOAD REPORT
# ============================================================

st.divider()

st.subheader("📥 Security Report")

report_buffer = io.StringIO()

writer = csv.writer(
    report_buffer
)

writer.writerow(
    [
        "Timestamp",
        "Event",
        "Result",
        "Level"
    ]
)

for row in database_events:

    writer.writerow(row)

report_data = report_buffer.getvalue()

st.download_button(
    label="📥 Download Security Report",
    data=report_data,
    file_name="anti_theft_locker_security_report.csv",
    mime="text/csv",
    use_container_width=True
)


# ============================================================
# DATABASE
# ============================================================

st.divider()

st.subheader("🗄️ Database Information")

d1, d2, d3 = st.columns(3)

with d1:
    st.metric(
        "Database",
        "SQLite"
    )

with d2:
    st.metric(
        "Stored Events",
        total_database_events
    )

with d3:
    st.metric(
        "Persistence",
        "Enabled"
    )


# ============================================================
# SYSTEM HEALTH
# ============================================================

st.divider()

st.subheader("⚙️ System Health")

h1, h2, h3, h4 = st.columns(4)

with h1:
    st.success("🟢 Authentication")
    st.caption("Operational")

with h2:
    st.success("🟢 Lock Controller")
    st.caption("Operational")

with h3:
    st.success("🟢 Alarm System")
    st.caption("Operational")

with h4:
    st.success("🟢 Event Logger")
    st.caption("Operational")


# ============================================================
# ARCHITECTURE
# ============================================================

st.divider()

with st.expander(
    "🧠 View System Architecture"
):

    st.code(
        """
USER
  |
  v
ADMIN LOGIN
  |
  v
VIRTUAL KEYPAD
  |
  v
AUTHENTICATION ENGINE
  |
  +----------------------+
  |                      |
CORRECT                 WRONG
  |                      |
  v                      v
UNLOCK              ATTEMPT COUNTER
  |                      |
  v                      v
AUTO LOCK           3 FAILED ATTEMPTS
                         |
                         v
                  SECURITY ALARM
                         |
                         v
                      LOCKOUT
                         |
                         v
                  SQLITE DATABASE
                         |
              +----------+----------+
              |                     |
              v                     v
          ANALYTICS             AUDIT LOG
              |                     |
              +----------+----------+
                         |
                         v
                  SECURITY REPORT
""",
        language="text"
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🔐 Control Center")

    st.success(
        "🟢 Administrator Logged In"
    )

    st.divider()

    st.subheader("System Configuration")

    st.write(
        "Authentication: **Password**"
    )

    st.write(
        f"Maximum Attempts: **{MAX_ATTEMPTS}**"
    )

    st.write(
        f"Auto Lock: **{UNLOCK_DURATION} seconds**"
    )

    st.write(
        "Database: **SQLite**"
    )

    st.divider()

    st.subheader("Controls")

    if st.session_state.locker_unlocked:

        if st.button(
            "🔒 Lock Locker",
            use_container_width=True
        ):

            manual_lock()
            st.rerun()

    if st.session_state.alarm:

        if st.button(
            "🔄 Reset Alarm",
            use_container_width=True
        ):

            reset_alarm()
            st.rerun()

    if st.button(
        "🧹 Clear Database Logs",
        use_container_width=True
    ):

        clear_database()

        st.success(
            "Database logs cleared."
        )

        st.rerun()

    st.divider()

    if st.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False

        save_event(
            "Admin Authentication",
            "Administrator Logout",
            "INFO"
        )

        st.rerun()

    st.divider()

    st.success("● System Online")


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
<div style="text-align:center; color:#64748b; padding:25px;">
<b>🔐 Anti-Theft Locker System</b><br>
Virtual Embedded Security & Access Control Project<br>
Python • Streamlit • SQLite • Authentication • Security Monitoring
</div>
""",
    unsafe_allow_html=True
)