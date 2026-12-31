

import streamlit as st
import joblib
import sqlite3
import os
import pandas as pd

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Lab Fix Assistant",
    page_icon="💻",
    layout="wide"
)

# ---------------------------------
# 2. DATABASE SETUP
# ---------------------------------

os.makedirs("database", exist_ok=True)

DB_PATH = "database/lab_issues.db"


def create_database():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            technician_required TEXT NOT NULL,
            technician_role TEXT,
            recommended_solution TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_issue(problem, category, priority, technician_required,
               technician_role, recommended_solution):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO issues (
            problem,
            category,
            priority,
            technician_required,
            technician_role,
            recommended_solution
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        problem,
        category,
        priority,
        technician_required,
        technician_role,
        recommended_solution
    ))

    conn.commit()
    conn.close()


def get_issue_history():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM issues ORDER BY id DESC",
        conn
    )

    conn.close()

    return df


create_database()


# ---------------------------------
# 3. LOAD TRAINED MODEL
# ---------------------------------

@st.cache_resource
def load_model():

    model = joblib.load("model/lab_decision_tree.pkl")
    tfidf = joblib.load("model/lab_tfidf.pkl")

    return model, tfidf


model, tfidf = load_model()


# ---------------------------------
# 4. TROUBLESHOOTING SOLUTIONS
# ---------------------------------

solutions = {

    "Booting": [
        "Check whether the power cable is properly connected.",
        "Check whether the power switch is ON.",
        "Check the monitor power and connection.",
        "Try restarting the computer.",
        "If the computer still does not start, contact the lab technician."
    ],

    "Performance": [
        "Close unnecessary applications.",
        "Check whether too many programs are running.",
        "Restart the computer.",
        "Check available disk space.",
        "If the computer is still slow, contact the lab technician."
    ],

    "Input Device": [
        "Check whether the keyboard or mouse is properly connected.",
        "Try connecting it to another USB port.",
        "Restart the computer.",
        "Check whether the device works on another computer.",
        "If the issue still exists, contact the lab technician."
    ],

    "Printer": [
        "Check whether the printer is switched ON.",
        "Check the USB or network connection.",
        "Check whether paper is available.",
        "Check printer ink or toner levels.",
        "Restart the printer and try printing again.",
        "If printing still fails, contact the lab technician."
    ],

    "Network": [
        "Check whether the network cable is connected properly.",
        "Check whether Wi-Fi is enabled.",
        "Restart the network connection.",
        "Restart the computer.",
        "If the internet is still unavailable, contact the lab technician."
    ],

    "Display": [
        "Check whether the monitor is switched ON.",
        "Check the monitor power cable.",
        "Check the HDMI or VGA cable connection.",
        "Select the correct monitor input source.",
        "If there is still no display, contact the lab technician."
    ],

    "Software": [
        "Check whether your computer meets the software requirements.",
        "Check whether sufficient disk space is available.",
        "Run the installer with appropriate permissions.",
        "Restart the computer and try installation again.",
        "If installation still fails, contact the lab technician."
    ]
}


# ---------------------------------
# 5. PRIORITY DETECTION
# ---------------------------------

def detect_priority(problem, category):

    problem = problem.lower().strip()

    critical_keywords = [
        "entire lab",
        "whole lab",
        "all computers",
        "all the computers",
        "multiple computers",
        "lab ke sabhi computers",
        "sabhi computers",
        "poore lab",
        "pura lab",
        "server down",
        "exam stopped"
    ]

    if any(word in problem for word in critical_keywords):
        return "Critical"

    minor_keywords = [
        "one key",
        "single key",
        "one button",
        "single button",
        "ek key",
        "ek button",
        "p key",
        "a key",
        "spacebar",
        "one mouse button"
    ]

    if category == "Input Device":
        if any(word in problem for word in minor_keywords):
            return "Medium"

    high_rules = {

        "Booting": [
            "not starting",
            "not booting",
            "won't start",
            "cannot start",
            "start nahi ho raha",
            "computer start nahi hota"
        ],

        "Performance": [
            "completely frozen",
            "system hangs",
            "computer is stuck",
            "system is not responding"
        ],

        "Input Device": [
            "entire keyboard",
            "whole keyboard",
            "keyboard not working",
            "keyboard is not working",
            "keyboard completely stopped",
            "full keyboard",
            "mouse not working",
            "mouse is not working",
            "keyboard bilkul kaam nahi kar raha",
            "keyboard kaam nahi kar raha"
        ],

        "Printer": [
            "printer is not printing",
            "printer not printing",
            "cannot print",
            "printing stopped",
            "printer kaam nahi kar raha",
            "printer print nahi kar raha"
        ],

        "Network": [
            "no internet",
            "internet not working",
            "internet connection is not working",
            "wifi not working",
            "network is down",
            "internet nahi chal raha"
        ],

        "Display": [
            "no signal",
            "no display",
            "screen is blank",
            "monitor not working",
            "display not working"
        ],

        "Software": [
            "installation failed",
            "software installation failed",
            "cannot install",
            "installation is not working"
        ]
    }

    category_keywords = high_rules.get(category, [])

    if any(word in problem for word in category_keywords):
        return "High"

    return "Medium"


# ---------------------------------
# 6. TECHNICIAN ROLES
# ---------------------------------

technician_roles = {

    "Booting": "Hardware Technician",
    "Performance": "System Technician",
    "Input Device": "Hardware Technician",
    "Printer": "Printer Technician",
    "Network": "Network Technician",
    "Display": "Hardware Technician",
    "Software": "Software Technician"
}


# ---------------------------------
# 7. APPLICATION TITLE
# ---------------------------------

st.title("💻 LAB FIX ASSISTANT")

st.subheader(
    "AI-Based Computer Laboratory Troubleshooting System"
)

st.write(
    "Enter your computer-related problem "
    "to identify the issue and get troubleshooting assistance."
)

st.divider()


# ---------------------------------
# 8. APPLICATION TABS
# ---------------------------------

tab1, tab2, tab3 = st.tabs([
    "🔍 Identify Problem",
    "📋 Issue History",
    "📊 Reports"
])


# ---------------------------------
# 9. IDENTIFY PROBLEM
# ---------------------------------

with tab1:

    problem = st.text_area(
        "Describe your computer problem:",
        placeholder="Example: My computer is not starting..."
    )

    if st.button("Identify Problem", type="primary"):

        if problem.strip():

            features = tfidf.transform([problem])

            prediction = model.predict(features)[0]

            priority = detect_priority(problem, prediction)

            if priority in ["High", "Critical"]:

                technician_required = "Yes"
                technician_role = technician_roles[prediction]

            else:

                technician_required = "No"
                technician_role = "Not Assigned"

            recommended_solution = "\n".join(
                solutions[prediction]
            )

            # Save issue in database
            save_issue(
                problem,
                prediction,
                priority,
                technician_required,
                technician_role,
                recommended_solution
            )

            # Save results in session
            st.session_state["problem"] = problem
            st.session_state["prediction"] = prediction
            st.session_state["priority"] = priority
            st.session_state["technician_required"] = technician_required
            st.session_state["technician_role"] = technician_role

            st.session_state["solution_version"] = (
                st.session_state.get("solution_version", 0) + 1
            )

            st.session_state["issue_saved"] = True

        else:

            st.warning("Please enter your computer problem.")

    # ---------------------------------
    # 10. DISPLAY RESULTS
    # ---------------------------------

    if "prediction" in st.session_state:

        prediction = st.session_state["prediction"]
        priority = st.session_state["priority"]

        st.success("Problem identified successfully!")

        if st.session_state.get("issue_saved", False):
            st.success("Issue successfully saved in database!")
            st.session_state["issue_saved"] = False

        st.write(
            "**Entered Problem:**",
            st.session_state["problem"]
        )

        st.subheader("Predicted Category")
        st.info(prediction)

        st.divider()

        st.subheader("Issue Priority")

        if priority == "Critical":
            st.error("Priority: Critical")

        elif priority == "High":
            st.warning("Priority: High")

        else:
            st.success("Priority: Medium")

        st.divider()

        st.subheader("Technician Assignment")

        if priority in ["High", "Critical"]:

            st.write("Technician Required: Yes")

            st.write(
                "Assigned Technician Role:",
                st.session_state["technician_role"]
            )

            if priority == "Critical":
                st.error("Urgent technician attention required.")

        else:

            st.write("Technician Required: No")

            st.info(
                "Please follow the recommended troubleshooting steps."
            )

        st.divider()

        st.subheader("Recommended Solution")

        st.write("Follow these troubleshooting steps:")

        version = st.session_state["solution_version"]

        for i, step in enumerate(solutions[prediction]):

            st.checkbox(
                f"Step {i+1}: {step}",
                key=f"solution_{version}_{i}"
            )


# ---------------------------------
# 11. ISSUE HISTORY
# ---------------------------------

with tab2:

    st.header("📋 Issue History")

    history = get_issue_history()

    if not history.empty:

        st.write("Previously reported computer problems:")

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        st.write("Total Recorded Issues:", len(history))

    else:

        st.info("No issues have been recorded yet.")


# ---------------------------------
# 12. REPORTING
# ---------------------------------

with tab3:

    st.header("📊 Issue Reports")

    report_data = get_issue_history()

    if not report_data.empty:

        total_issues = len(report_data)

        critical_count = (
            report_data["priority"] == "Critical"
        ).sum()

        high_count = (
            report_data["priority"] == "High"
        ).sum()

        medium_count = (
            report_data["priority"] == "Medium"
        ).sum()

        technician_count = (
            report_data["technician_required"] == "Yes"
        ).sum()

        # Summary metrics

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Issues", total_issues)
        col2.metric("High Issues", high_count)
        col3.metric("Critical Issues", critical_count)

        st.divider()

        st.subheader("Priority-wise Report")

        priority_counts = (
            report_data["priority"]
            .value_counts()
            .reindex(["Critical", "High", "Medium"], fill_value=0)
        )

        st.bar_chart(priority_counts)

        st.subheader("Category-wise Report")

        category_counts = report_data["category"].value_counts()

        st.bar_chart(category_counts)

        st.divider()

        st.subheader("Technician Assignment Report")

        st.metric(
            "Issues Requiring Technician",
            int(technician_count)
        )

        st.metric(
            "Issues Not Requiring Technician",
            total_issues - int(technician_count)
        )

        st.divider()

        # Download CSV Report

        st.subheader("Download Report")

        csv_data = report_data.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇️ Download Issue Report (CSV)",
            data=csv_data,
            file_name="lab_fix_issue_report.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No report available. First identify and record some issues."
        )
