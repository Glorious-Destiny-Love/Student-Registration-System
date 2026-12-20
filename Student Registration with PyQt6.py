import sys
import sqlite3
import os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QLineEdit, QHBoxLayout, QVBoxLayout, QGroupBox, QGridLayout,
    QComboBox, QRadioButton, QDateEdit, QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem
    )
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QPixmap 

#Database Function
def create_database():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")
    conn = sqlite3.connect(db_path)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS 
        students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reg_no TEXT UNIQUE,
            date_registered TEXT,
            full_name TEXT,
            class_name TEXT,
            dob TEXT,
            religion TEXT,
            gender TEXT,
            skills TEXT,
            father_name TEXT,
            mother_name TEXT,
            father_occupation TEXT,
            mother_occupation TEXT,
            photo_path TEXT
        )
    """)

    conn.commit()
    conn.close()

create_database()

#THE MAIN WINDOW
app = QApplication(sys.argv)
window = QWidget()
window.setObjectName("mainWindow")
window.setStyleSheet("""
    QWidget{
        font-family: Arial;
        font-size: 10pt;
    }

    QWidget#MainWindow{
        background-color: #1E293B;
    }

""")
window.setWindowTitle("System Registration System")
window.resize(1100, 700)
window.setMinimumSize(1000, 650)

main_layout = QVBoxLayout()
main_layout.setContentsMargins(20, 15, 20, 15)
main_layout.setSpacing(15)

student_photo_path = None

#============= Top Section =========================
top_layout = QHBoxLayout()
top_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
top_layout.setSpacing(10)

#Update Function
def update_student():
    reg_no  = reg_input.text()

    full_name = name_input.text()
    class_name = class_input.currentText()
    dob = dob_input.date().toString("dd-MM-yyyy")
    religion = religion_input.currentText()
    skills = skills_input.text()

    father_name = father_name_input.text()
    mother_name = mother_name_input.text()

    father_occupation = father_occupation_input.text()
    mother_occupation = mother_occupation_input.text()

    date_registered = date_input.date().toString("dd-MM-yyyy")

    if male_radio.isChecked():
        gender = "Male"
    elif female_radio.isChecked():
        gender = "Female"
    else:
        gender =""

    if not reg_no or not full_name or class_name == "Select Class" or religion == "Select Religion" or not gender:
        QMessageBox.warning(
            window,
            "Missing Information",
            "Please fill in the required student information"
        )
        return
    
    
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET date_registered = ?,
            full_name = ?,
            class_name = ?,
            dob = ?,
            religion = ?,
            gender = ?,
            skills = ?,
            father_name = ?,
            mother_name = ?,
            father_occupation = ?,
            mother_occupation = ?,
            photo_path = ?
        WHERE reg_no = ?
    """,(
        date_registered,
        full_name,
        class_name,
        dob,
        religion,
        gender,
        skills,
        father_name,
        mother_name,
        father_occupation,
        mother_occupation,
        student_photo_path,
        reg_no
    ))

    conn.commit()

    if cursor.rowcount > 0:
        QMessageBox.information(
            window,
            "Updated",
            f"{full_name}'s record has been updated succesfully!"
        )
    else:
        QMessageBox.warning(
            window,
            "Not Found",
            "No student record was found to update."
        )

        conn.close()

#Update button
update_btn = QPushButton("Update")
update_btn.setFixedSize(85, 38)
update_btn.clicked.connect(update_student)

#Delete Function
def delete_student():
    reg_no = reg_input.text()

    if not reg_no:
        QMessageBox.warning(
            window,
            "Delete Students",
            "Please search for a student first."
        ) 
        return

    confirm = QMessageBox.question(
        window,
        "Confirm Deletion",
        "Are you sure you want to delete this student's record?",

        QMessageBox.StandardButton.Yes |  QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No
    )

    if confirm == QMessageBox.StandardButton.Yes:
        db_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "students.db"
        )

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE reg_no = ?", (reg_no,))

    conn.commit()

    if cursor.rowcount > 0:
        QMessageBox.information(
            window,
            "Deleted",
            "Student record deleted successfully"
        )
    else:
        QMessageBox.warning(
            window,
            "Not Found",
            "No student record was found"
        )

    conn.close()

#Delete Button
delete_btn = QPushButton("Delete")
delete_btn.setFixedSize(85, 38)
delete_btn.clicked.connect(delete_student)

records_search = None

#View Students Function
def view_students():
    global records_window, table, class_filter, records_search

    records_window = QWidget()

    records_window.setWindowTitle("Registered Students")
    records_window.resize(900, 500)

    records_layout = QVBoxLayout()
    title = QLabel("REGISTERED STUDENTS")

    title.setAlignment(Qt.AlignmentFlag.AlignCenter)
    title.setStyleSheet("""
        font-size: 16pt;
        font-weight: bold;
        color: white;
    """)

    records_layout.addWidget(title)
    
    stats_layout = QHBoxLayout()

    total_label = QLabel("Total Students: 0")
    male_label = QLabel("Male Students: 0")
    female_label = QLabel("Female Students: 0")

    stats_layout.addWidget(total_label)
    stats_layout.addWidget(male_label)
    stats_layout.addWidget(female_label)

    records_layout.addLayout(stats_layout)
    
    table =  QTableWidget()
    table.cellClicked.connect(select_student)
    table.setColumnCount(6)

    table.setHorizontalHeaderLabels((
        "Reg. No",
        "Full Name",
        "Class",
        "Gender",
        "Religion",
        "Date Registered"
    ))

    
    records_layout.addWidget(table)
    
    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "students.db"
    )

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE gender = 'Male'")
    male_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE gender = 'Female'")
    female_students = cursor.fetchone()[0]

    total_label.setText(f"Total Students: {total_students}")
    male_label.setText(f"Male Students: {male_students}")
    female_label.setText(f"Female Students: {female_students}")

    cursor.execute("""
        SELECT reg_no, full_name, class_name, gender, religion, date_registered
        FROM students
    """)
    
    students = cursor.fetchall()
    table.setRowCount(len(students))
    for row_index, student in enumerate(students):
        for column_index, value in enumerate(student):
            table.setItem(row_index, column_index, QTableWidgetItem(str(value)))
    conn.close()


    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    table.horizontalHeader().setStretchLastSection(True)
    table.setAlternatingRowColors(True)

    records_window.setLayout(records_layout)

    filter_layout = QHBoxLayout()
    filter_label = QLabel("Filter by Class:")
    class_filter = QComboBox()
    class_filter.addItems([
        "All Classes",
        "JSS 1",
        "JSS 2",
        "JSS 3",
        "SSS 1",
        "SSS 2",
        "SSS 3"
    ])

    records_search = QLineEdit()
    records_search.setPlaceholderText("Search by name or registration number...")
    records_search.setFixedHeight(35)
    
    class_filter.currentIndexChanged.connect(search_records)
    records_search.textChanged.connect(search_records)

    filter_layout.addWidget(filter_label)
    filter_layout.addWidget(class_filter)
    filter_layout.addWidget(records_search)
    filter_layout.addStretch()
    records_layout.addLayout(filter_layout)


    records_window.show()

#Function for filtering student
def filter_students():
    global table, class_filter
    selected_class = class_filter.currentText()

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    if selected_class == "All Classes":
        cursor.execute("""
            SELECT reg_no, full_name, class_name, gender, religion, date_registered FROM students
        """)
    else:
        cursor.execute("""
            SELECT reg_no, full_name, class_name, gender, religion, date_registered FROM students WHERE class_name = ?
        """, (selected_class,))

    students = cursor.fetchall()
    conn.close()

    table.setRowCount(len(students))

    for row_index, student in enumerate(students):
        for column_index, value in enumerate(student):
            table.setItem(row_index, column_index, QTableWidgetItem(str(value)))



#Function for search under View Student
def search_records():
    global table, class_filter, records_search

    search_value = records_search.text().strip()
    selected_class = class_filter.currentText()

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    query = """
        SELECT reg_no, full_name, class_name, gender, religion, date_registered FROM students WHERE (full_name LIKE ? OR reg_no LIKE ?)
    """

    parameters = [
        f"%{search_value}%",
        f"%{search_value}%"
    ]

    if selected_class != "All Classes":
        query += " AND class_name = ?"

        parameters.append(selected_class)

    cursor.execute(query, parameters)

    students = cursor.fetchall()
    conn.close()

    table.setRowCount(len(students))

    for row_index, student in enumerate(students):
        for column_index, value in enumerate(student):
            table.setItem(row_index, column_index, QTableWidgetItem(str(value)))

    

#Function to Load a Selected Student
def select_student(row, colummn):
    global table, records_window
    reg_no = table.item(row, 0).text()
    search_input.setText(reg_no)
    search_student()
    records_window.close

#View Button
view_btn = QPushButton("View Students")
view_btn.setFixedSize(110, 38)
view_btn.clicked.connect(view_students)

#Title
title = QLabel("STUDENT REGISTRATION")
title.setAlignment(Qt.AlignmentFlag.AlignCenter)
title.setStyleSheet("""
    font-size: 20pt;
    font-weight: bold;
    color: white;
""")
title.setFixedHeight(45)

#Search Field
search_input = QLineEdit()
search_input.setPlaceholderText("Search Student....")
search_input.setFixedHeight(38)

#SEARCH FUNCTION
def search_student():
    search_value = search_input.text().strip()

    if not search_value:
        QMessageBox.warning(
            window,
            "Search",
            "Please enter a name or registration number."
        )
        return

    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "students.db"
    )

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM students
        WHERE reg_no = ? OR full_name LIKE ?
    """, (search_value, f"%{search_value}%"))

    student = cursor.fetchone()

    conn.close()

    if student is None:
        QMessageBox.information(
            window,
            "Not Found",
            "No student record found."
        )
        return

    reg_input.setText(student[1])

    date_input.setDate(
        QDate.fromString(student[2], "dd-MM-yyyy")
    )

    name_input.setText(student[3])

    class_input.setCurrentText(student[4])

    dob_input.setDate(
        QDate.fromString(student[5], "dd-MM-yyyy")
    )

    religion_input.setCurrentText(student[6])

    if student[7] == "Male":
        male_radio.setChecked(True)
    elif student[7] == "Female":
       female_radio.setChecked(True) 

    skills_input.setText(student[8])

    father_name_input.setText(student[9])
    mother_name_input.setText(student[10])

    father_occupation_input.setText(student[11])
    mother_occupation_input.setText(student[12])

    global student_photo_path

    student_photo_path = student[13]

    picture_label.clear()

    if student_photo_path and os.path.exists(student_photo_path):
        pixmap = QPixmap(student_photo_path)

        scaled_pixmap = pixmap.scaled(
            picture_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        picture_label.setPixmap(scaled_pixmap)
    else:
        picture_label.setText("Student Picture")


#Search Button
search_btn = QPushButton("🔍")
search_btn.setFixedSize(40, 38)
search_btn.clicked.connect(search_student)


#widgets
top_layout.addWidget(update_btn)
top_layout.addWidget(delete_btn)
top_layout.addWidget(view_btn)
top_layout.addWidget(title)
top_layout.addWidget(search_input, 1)
top_layout.addWidget(search_btn)


#============== STUDENT INFORMATION ==============
student_box = QGroupBox("Student's Information")

student_layout = QGridLayout()
student_layout.setHorizontalSpacing(12)
student_layout.setVerticalSpacing(18)

#FULL NAME
name_label = QLabel("Full Name:")
name_input = QLineEdit()

#Class
class_label = QLabel("Class:")
class_input = QComboBox()
class_input.addItems([
    "Select Class",
    "JSS 1",
    "JSS 2",
    "JSS 3",
    "SSS 1",
    "SSS 2",
    "SSS 3",
])
class_input.setMaxVisibleItems(7)

#DATE OF BIRTH
dob_label = QLabel("Date of Birth")
dob_input = QDateEdit()
dob_input.setCalendarPopup(True)
dob_input.setDisplayFormat("dd-MM-yyyy")
dob_input.setDate(QDate.currentDate())

#RELIGION
religion_label = QLabel("Religion:")
religion_input = QComboBox()
religion_input.addItems([
    "Select Religion",
    "Christian",
    "Muslim",
    "Others"
])

#GENDER
gender_label = QLabel("Gender:")
male_radio = QRadioButton("Male")
female_radio = QRadioButton("Female")

gender_layout = QHBoxLayout()
gender_layout.addWidget(male_radio)
gender_layout.addWidget(female_radio)

#SKILLS
skills_label = QLabel("Skills:")
skills_input = QLineEdit()

#Add widgets to grid
student_layout.addWidget(name_label, 0, 0)
student_layout.addWidget(name_input, 0, 1)
student_layout.addWidget(class_label, 0, 2)
student_layout.addWidget(class_input, 0, 3)
student_layout.addWidget(dob_label, 1, 0)
student_layout.addWidget(dob_input, 1, 1)
student_layout.addWidget(religion_label, 1, 2)
student_layout.addWidget(religion_input, 1, 3)
student_layout.addWidget(gender_label, 2, 0)
student_layout.addLayout(gender_layout, 2, 1)
student_layout.addWidget(skills_label, 2, 2)
student_layout.addWidget(skills_input, 2, 3)

student_box.setLayout(student_layout)


#=============== PARENT INFORMATION ================
parent_box = QGroupBox("Parent's Information")
parent_layout = QGridLayout()
parent_layout.setHorizontalSpacing(12)
parent_layout.setVerticalSpacing(12)

#Fathers Name
father_name_label = QLabel("Father's Name")
father_name_input = QLineEdit()

#Mothers Name
mother_name_label = QLabel("Mother's Name")
mother_name_input = QLineEdit()

#Father's Occupation
father_occupation_label = QLabel("Father's Occupation")
father_occupation_input = QLineEdit()

#Mother's Occupation
mother_occupation_label = QLabel("Mother's Occupation")
mother_occupation_input = QLineEdit()

#Add Widgets to Layout
parent_layout.addWidget(father_name_label, 0, 0)
parent_layout.addWidget(father_name_input, 0, 1)
parent_layout.addWidget(mother_name_label, 0, 2)
parent_layout.addWidget(mother_name_input, 0, 3)
parent_layout.addWidget(father_occupation_label, 1, 0)
parent_layout.addWidget(father_occupation_input, 1, 1)
parent_layout.addWidget(mother_occupation_label, 1, 2)
parent_layout.addWidget(mother_occupation_input, 1, 3)

parent_box.setLayout(parent_layout)
parent_box.setMaximumHeight(210)


#============= REGISTRATION DETAILS ====================
registration_layout = QHBoxLayout()
registration_layout.setSpacing(10)

#Function to Register Automatically

def generate_reg_number():
    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "students.db"
    )

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT reg_no FROM students")

    reg_numbers = cursor.fetchall()
    conn.close()

    if not reg_numbers:
        return "001"

    numbers = [int(row[0]) for row in reg_numbers] 

    next_number = max(numbers) + 1
    return f"{next_number:03d}"

#Registration Number
reg_label = QLabel("Registration No:")
reg_input = QLineEdit(generate_reg_number())
reg_input.setReadOnly(True)
reg_input.setFixedWidth(180)
reg_input.setFixedHeight(35)

#Date
date_label = QLabel("Date:")
date_input = QDateEdit()
date_input.setDate(QDate.currentDate())
date_input.setDisplayFormat("dd-MM-yyyy")
date_input.setReadOnly(True)
date_input.setFixedWidth(145)
date_input.setFixedHeight(35)


#Add Widgets
registration_layout.addWidget(reg_label)
registration_layout.addWidget(reg_input)
registration_layout.addStretch()
registration_layout.addWidget(date_label)
registration_layout.addWidget(date_input)


#============= RIGHT PANEL =====================
right_layout = QVBoxLayout()
right_layout.setSpacing(12)

#Student Picture Display
picture_label  = QLabel("Student's Picture")
picture_label.setFixedSize(190, 190)
picture_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
picture_label.setObjectName("pictureLabel")

#Upload Function
def upload_picture():
    global student_photo_path

    file_path, _ = QFileDialog.getOpenFileName(
        window,
        "Select Student Picture",
        "",
        "Image Files (*.png *.jpg *.jpeg *.bmp)"
    )

    if file_path:
        student_photo_path = file_path
        pixmap = QPixmap(file_path)
        scaled_pixmap = pixmap.scaled(
          picture_label.size(),
          Qt.AspectRatioMode.KeepAspectRatio,
          Qt.TransformationMode.SmoothTransformation 
        )
    picture_label.setPixmap(scaled_pixmap)

#Upload Button
upload_btn = QPushButton("📷 Upload Picture")
upload_btn.setObjectName("uploadButton")
upload_btn.setFixedSize(190, 38)
upload_btn.clicked.connect(upload_picture)

#Save Function
def save_student():
    full_name = name_input.text()
    class_name = class_input.currentText()
    dob = dob_input.date().toString("dd-MM-yyyy")
    religion = religion_input.currentText()
    skills = skills_input.text()

    father_name = father_name_input.text()
    mother_name = mother_name_input.text()

    father_occupation = father_occupation_input.text()
    mother_occupation = mother_occupation_input.text()

    date_registered = date_input.date().toString("dd-MM-yyyy")
    reg_no = reg_input.text()

    if male_radio.isChecked():
        gender = "Male"
    elif female_radio.isChecked():
        gender = "Female"
    else:
        gender = ""

    if not full_name or class_name == "Select Class" or religion == "Select Religion" or not gender:
        QMessageBox.warning(window, "Missing Information", "Please fill in the required student information")
        return

    try:
        db_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "students.db"
        )

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students (
                reg_no, date_registered, full_name, class_name,
                dob, religion, gender, skills,
                father_name, mother_name,
                father_occupation, mother_occupation,
                photo_path
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            reg_no, date_registered, full_name, class_name,
            dob, religion, gender, skills,
            father_name, mother_name,
            father_occupation, mother_occupation,
            student_photo_path
        ))

        conn.commit()
        conn.close()

        QMessageBox.information(
            window,
            "Success",
            f"{full_name} has been registered successfully!"
        )
        reg_input.setText(generate_reg_number())

    except sqlite3.Error as e:
        QMessageBox.critical(
            window,
            "Database Error",
            f"An error occurred while saving:\n{e}"
        )

    

#Save Button
save_btn = QPushButton("🗃️ Save")
save_btn.setObjectName("saveButton")
save_btn.setFixedSize(190, 38)
save_btn.clicked.connect(save_student)

#Reset Function
def reset_form():
    global student_photo_path

    name_input.clear()

    class_input.setCurrentIndex(0)

    dob_input.setDate(QDate.currentDate())

    religion_input.setCurrentIndex(0)

    male_radio.setChecked(False)
    female_radio.setChecked(False)

    skills_input.clear()

    father_name_input.clear()
    mother_name_input.clear()

    father_occupation_input.clear()
    mother_occupation_input.clear()

    picture_label.clear()
    picture_label.setText("Student Picture")

    student_photo_path = None

#Reset Button
reset_btn = QPushButton("🔁 Reset")
reset_btn.setObjectName("resetButton")
reset_btn.setFixedSize(190, 38)
reset_btn.clicked.connect(reset_form)

#EXIT FUNCTION
def exit_application():
    window.close()

#Exit Button
exit_btn = QPushButton("❌ Exit")
exit_btn.setObjectName("exitButton")
exit_btn.setFixedSize(190, 38)
exit_btn.clicked.connect(exit_application)

#Add Widgets to Right Layout
right_layout.addWidget(picture_label)
right_layout.addWidget(upload_btn)
right_layout.addWidget(save_btn)
right_layout.addWidget(reset_btn)
right_layout.addWidget(exit_btn)

right_layout.addStretch()


#================ CONTENT LAYOUT ==================
content_layout = QHBoxLayout()
content_layout.setSpacing(15)

#Left Side
left_layout = QVBoxLayout()
left_layout.setSpacing(15)

left_layout.addLayout(registration_layout)
left_layout.addWidget(student_box)
left_layout.addWidget(parent_box)

#Add Layouts to content layout 
content_layout.addLayout(left_layout, 5)
content_layout.addLayout(right_layout, 1)

#Add Everything to main layout 
main_layout.addLayout(top_layout)
main_layout.addLayout(content_layout)

#Set Layout to main window
window.setLayout(main_layout)
window.setStyleSheet("""
    QWidget#mainWindow {
        background-color: #1E293B;
    }

    QLabel {
        color: white;
        font-size: 10pt;
    }
    QLabel#pictureLabel{
        background-color: #0F172A;
        color: #CBD5E1;
        border: 2px dashed #64748B;
        border-radius: 10px;
        font-size: 11pt;
        font-weight: bold;
    }

    QGroupBox {
        background-color: #164E79;
        color: white;
        font-weight: bold;
        border: 2px solid #3B82A0;
        border-radius: 8px;
        margin-top: 12px;
        padding: 10px;
        font-size: 11pt;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }

    QLineEdit, QDateEdit, QComboBox {
        background-color: white;
        color: black;
        border: 1px solid #B0BEC5;
        border-radius: 5px;
        padding: 5px;
        min-height: 25px;
        font-size: 10pt;
    }

    QRadioButton {
        color: white;
        spacing: 8px;
    }
    QComboBox QAbstractItemView{
        background-color: white;
        color: black;
        selection-background-color: #2563EB;
        border: 1px solid #B0BEC5;
        padding: 5px;        
    }

    /* General Buttons */
    QPushButton {
        background-color: #334155;
        color: white;
        border: none;
        border-radius: 5px;
        padding: 8px 12px;
        font-weight: bold;
        font-size: 9pt;
    }

    QPushButton:hover {
        background-color: #475569;
    }

    /* Upload Button */
    QPushButton#uploadButton {
        background-color: #2563EB;
        color: white;
    }

    QPushButton#uploadButton:hover {
        background-color: #1D4ED8;
    }

    /* Save Button */
    QPushButton#saveButton {
        background-color: #16A34A;
    }

    QPushButton#saveButton:hover {
        background-color: #15803D;
    }

    /* Reset Button */
    QPushButton#resetButton {
        background-color: #D97706;
    }

    QPushButton#resetButton:hover {
        background-color: #B45309;
    }

    /* Exit Button */
    QPushButton#exitButton {
        background-color: #DC2626;
    }

    QPushButton#exitButton:hover {
        background-color: #B91C1C;
    }
""")

window.show()
sys.exit(app.exec())