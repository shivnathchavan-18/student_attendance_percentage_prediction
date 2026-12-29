
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Student Attendance Prediction",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# CONSTANTS
# ==========================================

CSV_FILE = "data.csv"
REQUIRED_COLUMNS = [
    "Student_ID",
    "Name",
    "Total_Lectures",
    "Attended_Lectures"
]

# ==========================================
# LOAD STUDENT DATA
# ==========================================

def load_data():

    try:
        df = pd.read_csv(CSV_FILE)

        if not all(col in df.columns for col in REQUIRED_COLUMNS):
            return pd.DataFrame(columns=REQUIRED_COLUMNS)

        return df[REQUIRED_COLUMNS]

    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame(columns=REQUIRED_COLUMNS)


def save_data(df):
    df.to_csv(CSV_FILE, index=False)


# ==========================================
# ATTENDANCE CALCULATION
# ==========================================

def calculate_attendance(total, attended):

    if total <= 0:
        return 0.0

    return round((attended / total) * 100, 2)


def get_status(percentage):

    if percentage >= 75:
        return "Safe"

    return "Shortage"


def predict_attendance(total, attended, upcoming, expected_rate):

    future_attended = int(
        np.ceil(upcoming * expected_rate / 100)
    )

    future_total = total + upcoming
    future_present = attended + future_attended

    if future_total <= 0:
        return 0.0

    return round(
        (future_present / future_total) * 100,
        2
    )


# ==========================================
# PREPARE DATA
# ==========================================

df = load_data()

if not df.empty:

    df["Total_Lectures"] = pd.to_numeric(
        df["Total_Lectures"], errors="coerce"
    )

    df["Attended_Lectures"] = pd.to_numeric(
        df["Attended_Lectures"], errors="coerce"
    )

    df = df.dropna(subset=[
        "Student_ID",
        "Total_Lectures",
        "Attended_Lectures"
    ])

    df["Total_Lectures"] = df["Total_Lectures"].astype(int)
    df["Attended_Lectures"] = df["Attended_Lectures"].astype(int)

    df = df[
        (df["Total_Lectures"] > 0) &
        (df["Attended_Lectures"] >= 0) &
        (df["Attended_Lectures"] <= df["Total_Lectures"])
    ].copy()

    df["Attendance_Percentage"] = df.apply(
        lambda row: calculate_attendance(
            row["Total_Lectures"],
            row["Attended_Lectures"]
        ),
        axis=1
    )

    df["Status"] = df["Attendance_Percentage"].apply(
        get_status
    )

# ==========================================
# APPLICATION TITLE
# ==========================================

st.title("🎓 Student Attendance Percentage Prediction")

st.write(
    "Analyze student attendance, calculate percentages "
    "and predict future attendance."
)

st.markdown("---")

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("📚 Navigation")

menu = st.sidebar.radio(
    "Choose a section",
    [
        "Dashboard",
        "Add Student",
        "Attendance Prediction",
        "Student Report"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info("Minimum required attendance: 75%")

# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.header("📊 Attendance Dashboard")

    if df.empty:

        st.warning(
            "No student records found. "
            "Please add students or check data.csv."
        )

    else:

        total_students = len(df)

        average_attendance = np.mean(
            df["Attendance_Percentage"]
        )

        safe_students = len(
            df[df["Attendance_Percentage"] >= 75]
        )

        shortage_students = total_students - safe_students

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Students",
            total_students
        )

        col2.metric(
            "Average Attendance",
            f"{average_attendance:.2f}%"
        )

        col3.metric(
            "Safe Students",
            safe_students
        )

        col4.metric(
            "Attendance Shortage",
            shortage_students
        )

        st.markdown("---")

        st.subheader("📋 Student Attendance Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Attendance chart

        st.subheader("📈 Attendance Percentage Chart")

        fig, ax = plt.subplots(figsize=(12, 5))

        ax.bar(
            df["Name"],
            df["Attendance_Percentage"]
        )

        ax.axhline(
            y=75,
            color="red",
            linestyle="--",
            label="75% Minimum Requirement"
        )

        ax.set_xlabel("Student Name")
        ax.set_ylabel("Attendance Percentage")
        ax.set_title("Student Attendance Analysis")

        ax.set_ylim(0, 110)
        ax.legend()

        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        # Pie chart

        st.subheader("📊 Attendance Status Distribution")

        fig2, ax2 = plt.subplots()

        ax2.pie(
            [safe_students, shortage_students],
            labels=["Safe", "Shortage"],
            autopct="%1.1f%%",
            startangle=90
        )

        ax2.set_title("Student Attendance Status")

        st.pyplot(fig2)
        plt.close(fig2)

# ==========================================
# ADD STUDENT
# ==========================================

elif menu == "Add Student":

    st.header("➕ Add New Student")

    with st.form("student_form"):

        student_id = st.number_input(
            "Student ID",
            min_value=1,
            step=1
        )

        name = st.text_input(
            "Student Name"
        )

        total = st.number_input(
            "Total Lectures",
            min_value=1,
            step=1
        )

        attended = st.number_input(
            "Attended Lectures",
            min_value=0,
            step=1
        )

        submit = st.form_submit_button(
            "Add Student"
        )

        if submit:

            if not name.strip():

                st.error("Please enter student name.")

            elif attended > total:

                st.error(
                    "Attended lectures cannot exceed total lectures."
                )

            elif student_id in df["Student_ID"].values:

                st.error("Student ID already exists.")

            else:

                new_student = pd.DataFrame([{
                    "Student_ID": int(student_id),
                    "Name": name.strip(),
                    "Total_Lectures": int(total),
                    "Attended_Lectures": int(attended)
                }])

                updated_df = pd.concat(
                    [df[REQUIRED_COLUMNS], new_student],
                    ignore_index=True
                )

                save_data(updated_df)

                st.success(
                    f"Student {name} added successfully!"
                )

                st.rerun()

# ==========================================
# ATTENDANCE PREDICTION
# ==========================================

elif menu == "Attendance Prediction":

    st.header("🔮 Student Attendance Prediction")

    if df.empty:

        st.warning("Please add students first.")

    else:

        selected_student = st.selectbox(
            "Select Student",
            df["Name"].tolist()
        )

        student = df[
            df["Name"] == selected_student
        ].iloc[0]

        total = int(student["Total_Lectures"])
        attended = int(student["Attended_Lectures"])

        current = calculate_attendance(
            total,
            attended
        )

        st.subheader("Current Attendance Details")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Lectures", total)

        col2.metric("Attended Lectures", attended)

        col3.metric(
            "Current Attendance",
            f"{current:.2f}%"
        )

        st.markdown("---")

        st.subheader("Predict Future Attendance")

        upcoming = st.number_input(
            "Upcoming Lectures",
            min_value=0,
            value=20,
            step=1
        )

        expected_rate = st.slider(
            "Expected Attendance Rate",
            min_value=0,
            max_value=100,
            value=90
        )

        if st.button("Predict Attendance"):

            predicted = predict_attendance(
                total,
                attended,
                int(upcoming),
                expected_rate
            )

            st.subheader("Prediction Result")

            st.metric(
                "Predicted Attendance",
                f"{predicted:.2f}%",
                delta=f"{predicted - current:.2f}%"
            )

            if predicted >= 75:

                st.success(
                    "Student is expected to meet the 75% requirement."
                )

            else:

                st.error(
                    "Student is expected to remain below 75%."
                )

# ==========================================
# STUDENT REPORT
# ==========================================

elif menu == "Student Report":

    st.header("📄 Student Attendance Report")

    if df.empty:

        st.warning("No student records available.")

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Student Report",
            data=csv_data,
            file_name="student_attendance_report.csv",
            mime="text/csv"
        )

        st.success(
            "Your attendance report is ready to download."
        )

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Student Attendance Percentage Prediction System | "
    "Developed using Python, Pandas, NumPy, Matplotlib and Streamlit"
)
