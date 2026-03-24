from datetime import datetime


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def add(self, data):
        new_node = Node(data)

        if self.head is None:
            self.head = new_node
        else:
            temp = self.head
            while temp.next is not None:
                temp = temp.next
            temp.next = new_node

    def to_list(self):
        result = []
        temp = self.head

        while temp is not None:
            result.append(temp.data)
            temp = temp.next

        return result


class Patient:
    def __init__(self, patient_id, name, severity):
        self.id = patient_id
        self.name = name
        self.severity = severity
        self.history = LinkedList()
        self.status = "Waiting"
        self.time = datetime.now().strftime("%H:%M:%S")

    def add_step(self, step):
        self.history.add(step)


class HospitalSystem:
    def __init__(self):
        self.patients = []
        self.queue = []
        self.stack = []
        self.doctors = []
        self.beds = [None] * 10
        self.counter = 1

    def add_patient(self, name, severity):
        patient = Patient(self.counter, name, severity)
        patient.add_step("Triage")
        self.patients.append(patient)

        if severity == "Low" or severity == "Medium":
            self.queue.append(patient)

        self.stack.append(("ADD_PATIENT", patient))
        self.counter += 1
        return patient

    def assign_bed(self, patient_name):
        selected_patient = None

        for patient in self.patients:
            if patient.name == patient_name:
                selected_patient = patient
                break

        if selected_patient is None:
            return False, "Patient not found"

        if selected_patient.status == "In Bed":
            return False, "This patient already has a bed"

        for i in range(len(self.beds)):
            if self.beds[i] is None:
                self.beds[i] = selected_patient
                selected_patient.status = "In Bed"
                selected_patient.add_step("Assigned to ICU Bed " + str(i + 1))
                self.stack.append(("ASSIGN_BED", selected_patient, i))
                return True, "Bed assigned successfully"

        return False, "No beds available"

    def add_doctor(self, doctor_name):
        if doctor_name.strip() == "":
            return False

        self.doctors.append(doctor_name)
        self.stack.append(("ADD_DOCTOR", doctor_name))
        return True

    def remove_doctor(self, doctor_name):
        if doctor_name in self.doctors:
            self.doctors.remove(doctor_name)
            self.stack.append(("REMOVE_DOCTOR", doctor_name))
            return True
        return False

    def search_doctor(self, doctor_name):
        for doctor in self.doctors:
            if doctor.lower() == doctor_name.lower():
                return True
        return False

    def add_intervention(self, patient_name, intervention):
        for patient in self.patients:
            if patient.name == patient_name:
                patient.add_step(intervention)
                self.stack.append(("ADD_INTERVENTION", patient, intervention))
                return True
        return False

    def undo(self):
        if len(self.stack) == 0:
            return "Nothing to undo"

        action = self.stack.pop()

        if action[0] == "ADD_PATIENT":
            patient = action[1]

            if patient in self.patients:
                self.patients.remove(patient)

            if patient in self.queue:
                self.queue.remove(patient)

            for i in range(len(self.beds)):
                if self.beds[i] == patient:
                    self.beds[i] = None

            return "Last patient registration undone"

        if action[0] == "ASSIGN_BED":
            patient = action[1]
            bed_index = action[2]
            self.beds[bed_index] = None
            patient.status = "Waiting"
            return "Last bed assignment undone"

        if action[0] == "ADD_DOCTOR":
            doctor_name = action[1]
            if doctor_name in self.doctors:
                self.doctors.remove(doctor_name)
            return "Last doctor added undone"

        if action[0] == "REMOVE_DOCTOR":
            doctor_name = action[1]
            self.doctors.append(doctor_name)
            return "Last doctor removal undone"

        if action[0] == "ADD_INTERVENTION":
            patient = action[1]
            steps = patient.history.to_list()

            if len(steps) > 0:
                new_history = LinkedList()
                for i in range(len(steps) - 1):
                    new_history.add(steps[i])
                patient.history = new_history

            return "Last intervention undone"

        return "Undo completed"

    def get_patients_data(self):
        data = []

        for patient in self.patients:
            data.append({
                "ID": patient.id,
                "Name": patient.name,
                "Severity": patient.severity,
                "Status": patient.status,
                "Arrival Time": patient.time
            })

        return data

    def get_queue_data(self):
        data = []

        for i in range(len(self.queue)):
            patient = self.queue[i]
            data.append({
                "Position": i + 1,
                "Name": patient.name,
                "Severity": patient.severity,
                "Status": patient.status
            })

        return data

    def get_beds_data(self):
        data = []

        for i in range(len(self.beds)):
            if self.beds[i] is None:
                data.append({
                    "Bed": "Bed " + str(i + 1),
                    "Status": "Free",
                    "Patient": "-"
                })
            else:
                data.append({
                    "Bed": "Bed " + str(i + 1),
                    "Status": "Occupied",
                    "Patient": self.beds[i].name
                })

        return data