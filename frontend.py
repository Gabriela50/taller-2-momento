import streamlit as st
import pandas as pd
from backend import HospitalSystem

st.set_page_config(page_title="Hospital Triage System", page_icon="🏥", layout="wide")

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #f1fbf5, #eef7ff);
    }

    h1, h2, h3 {
        color: #345b63;
    }

    .main-title {
        background: linear-gradient(90deg, #d9f7e6, #dff1ff);
        padding: 18px;
        border-radius: 18px;
        text-align: center;
        color: #2f4f6f;
        font-weight: bold;
        font-size: 34px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
        margin-bottom: 15px;
    }

    .info-box {
        background: #edf7ff;
        border-left: 8px solid #a8d8ff;
        padding: 12px;
        border-radius: 12px;
        color: #3d5a80;
        font-weight: 500;
    }

    .metric-card {
        background: #ffffffee;
        border-radius: 18px;
        padding: 14px;
        text-align: center;
        border: 1px solid #d6efe0;
        box-shadow: 0 4px 10px rgba(0,0,0,0.04);
    }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #e8f8ef, #eaf4ff);
    }

    .stButton > button {
        background: linear-gradient(90deg, #d9f7e6, #d8ecff);
        color: #2f4f6f;
        border: none;
        border-radius: 12px;
        padding: 10px 18px;
        font-weight: bold;
    }

    .stButton > button:hover {
        background: linear-gradient(90deg, #c8efd9, #c7e4ff);
        color: #24425c;
    }
</style>
""", unsafe_allow_html=True)

if "hospital_system" not in st.session_state:
    st.session_state.hospital_system = HospitalSystem()

system = st.session_state.hospital_system

if not hasattr(system, "beds"):
    st.session_state.hospital_system = HospitalSystem()
    system = st.session_state.hospital_system

st.markdown('<div class="main-title">🏥 Hospital Triage and Emergency Flow System</div>', unsafe_allow_html=True)
st.markdown('<div class="info-box">Dashboard for beds, queue, doctors, actions, and patient profile.</div>', unsafe_allow_html=True)

menu = st.sidebar.selectbox(
    "Select a module",
    [
        "Dashboard",
        "Add Patient",
        "Queue",
        "Beds",
        "Doctors",
        "Interventions",
        "Undo",
        "Reset System"
    ]
)

if menu == "Dashboard":
    st.subheader("General Dashboard")

    beds_data = system.get_beds_data()
    occupied_beds = 0

    for bed in beds_data:
        if bed["Status"] == "Occupied":
            occupied_beds += 1

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Total Patients</h3>
            <h2>{len(system.patients)}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Patients in Queue</h3>
            <h2>{len(system.queue)}</h2>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Occupied Beds</h3>
            <h2>{occupied_beds}</h2>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.subheader("Patients")
    patients_data = system.get_patients_data()

    if len(patients_data) > 0:
        st.dataframe(pd.DataFrame(patients_data), use_container_width=True)
    else:
        st.info("No patients registered")

    st.subheader("Beds Grid")
    st.dataframe(pd.DataFrame(beds_data), use_container_width=True)

elif menu == "Add Patient":
    st.subheader("Register Patient")

    name = st.text_input("Patient Name")
    severity = st.selectbox("Severity", ["Low", "Medium", "High", "Critical"])

    if st.button("Add Patient"):
        if name.strip() == "":
            st.error("Please enter the patient name")
        else:
            patient = system.add_patient(name, severity)
            st.success("Patient added successfully")
            st.write("**Patient ID:**", patient.id)
            st.write("**Patient Name:**", patient.name)
            st.write("**Severity:**", patient.severity)
            st.write("**Status:**", patient.status)

elif menu == "Queue":
    st.subheader("General Waiting Queue (FIFO)")

    queue_data = system.get_queue_data()

    if len(queue_data) > 0:
        st.dataframe(pd.DataFrame(queue_data), use_container_width=True)
    else:
        st.info("Queue is empty")

elif menu == "Beds":
    st.subheader("ICU Beds (Array)")
    beds_data = system.get_beds_data()
    st.dataframe(pd.DataFrame(beds_data), use_container_width=True)

    st.markdown("---")
    st.subheader("Assign Bed")

    patient_names = []
    for patient in system.patients:
        patient_names.append(patient.name)

    if len(patient_names) > 0:
        selected_patient = st.selectbox("Select patient", patient_names)

        if st.button("Assign ICU Bed"):
            success, message = system.assign_bed(selected_patient)

            if success:
                st.success(message)
            else:
                st.error(message)
    else:
        st.info("No patients available")

elif menu == "Doctors":
    st.subheader("Doctors Directory (Native List)")

    doctor_name = st.text_input("Doctor name")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Add Doctor"):
            if system.add_doctor(doctor_name):
                st.success("Doctor added")
            else:
                st.error("Enter a valid doctor name")

    with col2:
        if st.button("Remove Doctor"):
            if system.remove_doctor(doctor_name):
                st.success("Doctor removed")
            else:
                st.error("Doctor not found")

    with col3:
        if st.button("Search Doctor"):
            if system.search_doctor(doctor_name):
                st.success("Doctor found")
            else:
                st.warning("Doctor not found")

    st.markdown("---")

    if len(system.doctors) > 0:
        st.dataframe(pd.DataFrame({"Doctors": system.doctors}), use_container_width=True)
    else:
        st.info("No doctors registered")

elif menu == "Interventions":
    st.subheader("Patient Intervention History (Singly Linked List)")

    patient_names = []
    for patient in system.patients:
        patient_names.append(patient.name)

    if len(patient_names) > 0:
        selected_patient = st.selectbox("Select patient", patient_names)
        intervention = st.text_input("New intervention")

        if st.button("Add Intervention"):
            if intervention.strip() == "":
                st.error("Enter an intervention")
            else:
                success = system.add_intervention(selected_patient, intervention)
                if success:
                    st.success("Intervention added")
                else:
                    st.error("Could not add intervention")

        st.markdown("---")
        st.subheader("Current History")

        for patient in system.patients:
            if patient.name == selected_patient:
                history_steps = patient.history.to_list()

                if len(history_steps) > 0:
                    for i in range(len(history_steps)):
                        st.write(str(i + 1) + ". " + history_steps[i])
                else:
                    st.info("No interventions yet")
    else:
        st.info("No patients registered")

elif menu == "Undo":
    st.subheader("Undo Last Action (Stack)")

    if st.button("Undo Last Action"):
        result = system.undo()
        st.warning(result)

elif menu == "Reset System":
    st.subheader("Reset System")
    st.warning("This will clear all current data.")

    if st.button("Reset Now"):
        st.session_state.hospital_system = HospitalSystem()
        st.success("System restarted successfully")
        st.rerun()