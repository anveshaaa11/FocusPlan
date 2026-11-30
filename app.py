# =====================================================================
# FocusPlan - SIMPLIFIED VERSION
# Uses only what is taught in Experiential Labs E3 to E7.
#
# TAG LEGEND (used in the comments):
#   [E3] Module Review          [E4] String Slicing and Methods
#   [E5] Loop Control           [E6] in / enumerate / zip
#   [E7] Integrated Collection Processing
#
# [NOT IN E3-E7] marks the only 4 things the decks do not teach:
#   1. Flask (the website itself)   2. open/read/write/close (saving files)
#   3. date.today() and date()      4. float() (decimal risk like 0.8)
# =====================================================================

# [NOT IN E3-E7] Imports: Flask connects the HTML forms to our Python
# functions, and date gives today's date for the deadline urgency score.
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import date

# [NOT IN E3-E7] Create the website object and set the secret key that
# Flask needs in order to show flash messages.
app = Flask(__name__)
app.secret_key = "focusplan_local_key"

# [E7 Coding standards: named CAPITAL constants] File names are written
# once at the top so they are never typed twice.
ATTENDANCE_FILE = "data/attendance.csv"
BOOKING_FILE = "data/bookings.csv"
TIMETABLE_FILE = "data/timetable.csv"
REQUEST_FILE = "data/requests.csv"

# [E7 Lists] The column headings of each file, in file order. A list can
# continue on the next line inside the brackets.
ATTENDANCE_HEADINGS = ["student", "subject", "attended", "total"]
BOOKING_HEADINGS = ["group", "room", "date", "start", "end", "purpose"]
TIMETABLE_HEADINGS = ["student", "subject", "date", "start", "end"]
REQUEST_HEADINGS = ["group", "room", "date", "start", "end", "deadline",
                    "members", "attendance_risk", "purpose"]


# ---------------------------------------------------------------------
# FILE HELPERS (one record per line, values separated by commas)
# ---------------------------------------------------------------------

# [E3 f-strings + E4 Slicing + E7 Task A: function returns a result]
# Turns a list of values into one comma-separated line. Each value is
# added to the text followed by a comma, then [:-1] cuts off the last
# extra comma.
def make_line(values):
    line = ""
    for value in values:
        line = line + f"{value}" + ","
    return line[:-1]


# [E7 Task A: clean_records + Task B: organise] Reads a file and returns
# a list of dictionaries, one per record.
# - The file is opened, read as one string, and closed [NOT IN E3-E7].
# - [E4 Replace and split] split("\n") cuts the text into a list of lines.
# - [E4 Slicing] lines[1:] skips the heading line.
# - [E5 Skip with continue: skip absentees] blank lines are skipped.
# - [E6 Part 3 Report card: zip] each heading is paired with its value
#   and stored in a dictionary [E7 Task B: d[key] = v].
def read_data(file_name, headings):
    f = open(file_name, "r")
    text = f.read()
    f.close()
    records = []
    lines = text.split("\n")
    for line in lines[1:]:
        line = line.strip()
        if line == "":
            continue
        row = {}
        for key, value in zip(headings, line.split(",")):
            row[key] = value.strip()
        records.append(row)
    return records


# [NOT IN E3-E7: file writing] Adds ONE new record to the end of a file
# ("a" = append). make_line builds the line [E7 Task A: function call].
def add_data(file_name, values):
    f = open(file_name, "a")
    f.write(make_line(values) + "\n")
    f.close()


# [E7 Task E: nested loop (L11) + Task B: d[key]] Replaces the whole file
# ("w" = write). Writes the heading line, then for every record (outer
# loop) collects its values in heading order (inner loop) and writes
# them as one line.
def save_data(file_name, headings, records):
    f = open(file_name, "w")
    f.write(make_line(headings) + "\n")
    for record in records:
        values = []
        for key in headings:
            values.append(record[key])
        f.write(make_line(values) + "\n")
    f.close()


# [E4 Cleaning: strip + E3 Conditionals] Makes sure a data file exists.
# "a" creates the file if missing without erasing it. If the file is
# completely empty, only the heading line is written.
def create_file(file_name, headings):
    f = open(file_name, "a")
    f.close()
    f = open(file_name, "r")
    text = f.read()
    f.close()
    if text.strip() == "":
        save_data(file_name, headings, [])


# ---------------------------------------------------------------------
# VALIDATION HELPERS (replace the old try/except and strptime)
# ---------------------------------------------------------------------

# [E4 Slicing + E4 Checking content: isdigit + E3 Chained range
# 0 <= marks <= 100] Checks that text looks like 2026-11-30:
# right length, dashes in the right places, year/month/day are digits
# ("validate before converting"), month is 1-12 and day is 1-31.
def valid_date(text):
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        year = text[0:4]
        month = text[5:7]
        day = text[8:10]
        if year.isdigit() and month.isdigit() and day.isdigit():
            return 1 <= int(month) <= 12 and 1 <= int(day) <= 31
    return False


# [E4 Slicing + E4 isdigit + E3 and operator] Checks that text looks
# like 10:30: right length, colon in the middle, both parts are digits,
# hours 0-23 and minutes 0-59.
def valid_time(text):
    if len(text) == 5 and text[2] == ":":
        hours = text[0:2]
        minutes = text[3:5]
        if hours.isdigit() and minutes.isdigit():
            return int(hours) <= 23 and int(minutes) <= 59
    return False


# [E7 Task E: counts.get(w, 0) default + E4 Chaining: strip then replace]
# Reads one text box from a form, strips the spaces, and replaces commas
# with spaces so they cannot break our comma-separated files.
def get_text(field_name):
    return request.form.get(field_name, "").strip().replace(",", " ")


# ---------------------------------------------------------------------
# PROJECT LOGIC
# ---------------------------------------------------------------------

# [E3 Report card: validation + Operators + int() + E4 find() returns -1
# on failure + E7 Task B: return two values] Returns the attendance
# percentage and the number of classes that can still be missed while
# staying at 75%. Invalid numbers return -1 (meaning "invalid"). A
# negative number of safe skips is changed to 0.
def calculate_attendance(attended, total):
    if total <= 0 or attended < 0 or attended > total:
        return -1, 0
    percentage = attended / total * 100
    safe_skips = int((attended / 0.75) - total)
    if safe_skips < 0:
        safe_skips = 0
    return percentage, safe_skips


# [E3 Operators: comparison + and (Quick quiz 5: print a comparison
# directly)] True when two time slots overlap.
def times_overlap(start_one, end_one, start_two, end_two):
    return start_one < end_two and start_two < end_one


# [E6 Part 2 Numbered marks list: enumerate + E5 Skip with continue +
# E5 Search with break: find a name in a guest list] Checks whether a
# room is already booked. enumerate gives each booking's position;
# continue skips the booking being edited (so it cannot clash with
# itself); break stops at the first clash found. Returns True or False.
def has_booking_conflict(bookings, room, booking_date, start, end, skip_number):
    conflict = False
    for number, item in enumerate(bookings):
        if number == skip_number:
            continue
        if item["room"] == room and item["date"] == booking_date:
            if times_overlap(start, end, item["start"], item["end"]):
                conflict = True
                break
    return conflict


# [E5 Search with break + E6 enumerate + E4 find() -1 = not found]
# Finds the position of one booking in the list. Starts at -1 ("not
# found"), and when all four details match it remembers the position
# and breaks out of the loop.
def find_booking_number(bookings, group, room, booking_date, start):
    found = -1
    for number, item in enumerate(bookings):
        if (item["group"] == group and item["room"] == room
                and item["date"] == booking_date and item["start"] == start):
            found = number
            break
    return found


# [E7 Task C: small function reused + E3 and operator] Returns the
# subjects that clash with a requested time slot, as text ("" = no
# clash). For each timetable row of the same student and date that
# overlaps, the subject is added, with ", " between subjects.
def find_timetable_clashes(student, booking_date, start, end):
    timetable = read_data(TIMETABLE_FILE, TIMETABLE_HEADINGS)
    clash_subjects = ""
    for entry in timetable:
        if entry["student"] == student and entry["date"] == booking_date:
            if times_overlap(start, end, entry["start"], entry["end"]):
                if clash_subjects != "":
                    clash_subjects = clash_subjects + ", "
                clash_subjects = clash_subjects + entry["subject"]
    return clash_subjects


# [E4 Replace and split + E3 int() + E3 Operators] Calculates a priority
# score. The deadline text is split into year, month, day and turned
# into a date [NOT IN E3-E7: date()]. Days left until the deadline come
# from today's date [NOT IN E3-E7: date.today()] and cannot be negative.
# A nearer deadline, a bigger group and a higher attendance risk all
# increase the score.
def calculate_priority(deadline, members, attendance_risk):
    parts = deadline.split("-")
    deadline_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
    days_left = (deadline_date - date.today()).days
    if days_left < 0:
        days_left = 0
    urgency_score = 50 / (days_left + 1)
    group_score = members * 2
    risk_score = attendance_risk * 20
    return urgency_score + group_score + risk_score


# [E6 enumerate + E7 Two ways, Task E: "sort the pairs by count" +
# E7 Task B: d[key] = v] Returns all requests, highest score first.
# - Each request gets a "score" key (float() is [NOT IN E3-E7]).
# - A [score, position] pair is stored for every request.
# - pairs.sort(reverse=True) puts the biggest score first.
# - The requests are then collected in that order.
def get_ranked_requests():
    requests = read_data(REQUEST_FILE, REQUEST_HEADINGS)
    pairs = []
    for number, item in enumerate(requests):
        item["score"] = calculate_priority(item["deadline"], int(item["members"]), float(item["attendance_risk"]))
        pairs.append([item["score"], number])
    pairs.sort(reverse=True)
    ranked = []
    for score, number in pairs:
        ranked.append(requests[number])
    return ranked


# [E3 f-strings + E7 Task C: round(x, 1) + E7 Task A: for loop over
# records] Writes FocusPlan_Report.txt [NOT IN E3-E7: file writing].
# Three sections: attendance (with percentage and safe skips), bookings,
# and ranked priority requests.
def generate_report():
    attendance = read_data(ATTENDANCE_FILE, ATTENDANCE_HEADINGS)
    bookings = read_data(BOOKING_FILE, BOOKING_HEADINGS)
    requests = get_ranked_requests()
    f = open("FocusPlan_Report.txt", "w")
    f.write("FOCUSPLAN PROJECT REPORT\n")
    f.write("========================\n\n")

    # Attendance section: one line per record.
    f.write("ATTENDANCE RECORDS\n")
    for item in attendance:
        percentage, skips = calculate_attendance(int(item["attended"]), int(item["total"]))
        f.write(f"{item['student']} - {item['subject']}: {round(percentage, 2)}% attendance, safe skips: {skips}\n")

    # Bookings section: one line per booking.
    f.write("\nROOM BOOKINGS\n")
    for item in bookings:
        f.write(f"{item['group']} - {item['room']} - {item['date']} {item['start']}-{item['end']}\n")

    # Priority section: one line per request, already ranked.
    f.write("\nPRIORITY REQUESTS\n")
    for item in requests:
        f.write(f"{item['group']} - Priority score: {round(item['score'], 2)}\n")
    f.close()


# ---------------------------------------------------------------------
# WEBSITE PAGES (each route = one form or button on the page)
# ---------------------------------------------------------------------

# [E7 Task B: dictionary + E3/E4 len()] Home page. Reads the three
# lists and builds a dictionary of counts for the summary boxes, then
# fills the HTML page [NOT IN E3-E7: Flask route and render_template].
@app.route("/")
def home():
    attendance = read_data(ATTENDANCE_FILE, ATTENDANCE_HEADINGS)
    bookings = read_data(BOOKING_FILE, BOOKING_HEADINGS)
    requests = get_ranked_requests()
    summary = {"attendance_count": len(attendance),
               "booking_count": len(bookings),
               "request_count": len(requests)}
    return render_template("index.html", summary=summary, attendance=attendance,
                           bookings=bookings, requests=requests)


# [E3 input + E4 Checking content: isdigit ("validate input before you
# convert it") + E3 Eligibility checker: nested if + E3 or operator]
# Attendance form. Values are read as text first; only if both are whole
# numbers are they converted with int(). Missing or invalid details give
# an error message, otherwise the record is saved and the percentage and
# safe skips are shown.
@app.route("/attendance", methods=["POST"])
def attendance():
    student = get_text("student")
    subject = get_text("subject")
    attended = request.form.get("attended", "").strip()
    total = request.form.get("total", "").strip()
    if attended.isdigit() and total.isdigit():
        percentage, skips = calculate_attendance(int(attended), int(total))
        if student == "" or subject == "" or percentage == -1:
            flash("Enter valid details. Attended classes cannot exceed total classes.")
        else:
            add_data(ATTENDANCE_FILE, [student, subject, int(attended), int(total)])
            flash(f"Attendance saved. Percentage: {round(percentage, 2)}%. Safe skips: {skips}")
    else:
        flash("Please enter whole numbers for attended and total classes.")
    return redirect(url_for("home"))


# [E3 Eligibility checker: nested if + E3 and/or operators + E5 break/
# continue inside has_booking_conflict] Room booking form. Checks the
# date and times, then the required fields, then asks
# has_booking_conflict (-1 means "skip no booking"). Saves the booking
# only if there is no overlap.
@app.route("/booking", methods=["POST"])
def booking():
    group = get_text("group")
    room = get_text("room")
    booking_date = request.form.get("date", "").strip()
    start = request.form.get("start", "").strip()
    end = request.form.get("end", "").strip()
    purpose = get_text("purpose")
    if valid_date(booking_date) and valid_time(start) and valid_time(end):
        if group == "" or room == "" or purpose == "" or start >= end:
            flash("Enter all booking details and ensure the end time is later.")
        else:
            bookings = read_data(BOOKING_FILE, BOOKING_HEADINGS)
            if has_booking_conflict(bookings, room, booking_date, start, end, -1):
                flash("Booking rejected: this room already has an overlapping booking.")
            else:
                add_data(BOOKING_FILE, [group, room, booking_date, start, end, purpose])
                flash("Room booking saved successfully.")
    else:
        flash("Enter a valid date and time.")
    return redirect(url_for("home"))


# [E3 elif ladder + E5 Search with break + E6 enumerate + E4 find() -1
# + E7 Task B: dictionary] Edit booking form. The "old_" values identify
# which booking was chosen. After the same validation as a new booking:
# - not found (-1) gives an error,
# - a clash with ANOTHER booking gives an error (the booking's own
#   position is skipped with continue),
# - otherwise the booking is replaced by a new dictionary and the file
#   is saved again.
@app.route("/edit_booking", methods=["POST"])
def edit_booking():
    old_group = request.form.get("old_group", "")
    old_room = request.form.get("old_room", "")
    old_date = request.form.get("old_date", "")
    old_start = request.form.get("old_start", "")
    group = get_text("group")
    room = get_text("room")
    booking_date = request.form.get("date", "").strip()
    start = request.form.get("start", "").strip()
    end = request.form.get("end", "").strip()
    purpose = get_text("purpose")
    if valid_date(booking_date) and valid_time(start) and valid_time(end):
        if group == "" or room == "" or purpose == "" or start >= end:
            flash("Enter all booking details and ensure the end time is later.")
        else:
            bookings = read_data(BOOKING_FILE, BOOKING_HEADINGS)
            number = find_booking_number(bookings, old_group, old_room, old_date, old_start)
            if number == -1:
                flash("The booking could not be found. Refresh the page and try again.")
            elif has_booking_conflict(bookings, room, booking_date, start, end, number):
                flash("Changes not saved: the new time overlaps another booking in this room.")
            else:
                bookings[number] = {"group": group, "room": room, "date": booking_date,
                                    "start": start, "end": end, "purpose": purpose}
                save_data(BOOKING_FILE, BOOKING_HEADINGS, bookings)
                flash("Booking updated successfully.")
    else:
        flash("Enter a valid date and time.")
    return redirect(url_for("home"))


# [E5 Search with break + E6 enumerate + E7 Task E: del counts[best]]
# Cancel booking button. Finds the booking's position; if found, del
# removes it from the list and the file is saved again, otherwise an
# error message is shown.
@app.route("/cancel_booking", methods=["POST"])
def cancel_booking():
    old_group = request.form.get("old_group", "")
    old_room = request.form.get("old_room", "")
    old_date = request.form.get("old_date", "")
    old_start = request.form.get("old_start", "")
    bookings = read_data(BOOKING_FILE, BOOKING_HEADINGS)
    number = find_booking_number(bookings, old_group, old_room, old_date, old_start)
    if number == -1:
        flash("The booking could not be found. Refresh the page and try again.")
    else:
        del bookings[number]
        save_data(BOOKING_FILE, BOOKING_HEADINGS, bookings)
        flash("Booking cancelled successfully.")
    return redirect(url_for("home"))


# [E4 Replace: replace(old, new, 1) limits to one + E4 isdigit + E3 int()
# + E3 and/or operators] Priority request form. Everything is read as
# text. One dot is removed from the risk text so "0.8" can be checked
# with isdigit. If dates, times, members and risk are all valid, they
# are converted (float() is [NOT IN E3-E7]) and checked for empty
# fields, zero members, risk above 1 and bad time order, then saved.
# (A negative risk can never pass isdigit, so only "above 1" is tested.)
@app.route("/request", methods=["POST"])
def room_request():
    group = get_text("group")
    room = get_text("room")
    booking_date = request.form.get("date", "").strip()
    start = request.form.get("start", "").strip()
    end = request.form.get("end", "").strip()
    deadline = request.form.get("deadline", "").strip()
    purpose = get_text("purpose")
    members = request.form.get("members", "").strip()
    risk = request.form.get("risk", "").strip()
    risk_digits = risk.replace(".", "", 1)
    if valid_date(booking_date) and valid_date(deadline) and valid_time(start) and valid_time(end):
        if members.isdigit() and risk_digits.isdigit():
            members = int(members)
            risk = float(risk)
            if group == "" or room == "" or purpose == "" or members <= 0 or risk > 1 or start >= end:
                flash("Check the request details. Risk must be between 0 and 1.")
            else:
                add_data(REQUEST_FILE, [group, room, booking_date, start, end, deadline,
                                        members, risk, purpose])
                flash("Priority request added. See the ranked list below.")
        else:
            flash("Check that dates, times, group size and attendance risk are valid.")
    else:
        flash("Check that dates, times, group size and attendance risk are valid.")
    return redirect(url_for("home"))


# [E3 Eligibility checker: nested if + E7 Task C: reuse of a small
# function] Timetable clash form. After validating the date, times and
# student name, find_timetable_clashes returns the clashing subjects as
# text. An empty text means no clash.
@app.route("/clash", methods=["POST"])
def clash():
    student = get_text("student")
    booking_date = request.form.get("date", "").strip()
    start = request.form.get("start", "").strip()
    end = request.form.get("end", "").strip()
    if valid_date(booking_date) and valid_time(start) and valid_time(end):
        if student == "" or start >= end:
            flash("Enter a student name and a valid time range.")
        else:
            clash_subjects = find_timetable_clashes(student, booking_date, start, end)
            if clash_subjects == "":
                flash("No timetable clash found in the saved timetable.")
            else:
                flash("Timetable clash with: " + clash_subjects)
    else:
        flash("Enter a valid date and time.")
    return redirect(url_for("home"))


# [E7 Task A: a function that does one job] "Generate text report" link.
# Calls generate_report, then shows a message and returns to the home page.
@app.route("/report")
def report():
    generate_report()
    flash("Text report created as FocusPlan_Report.txt.")
    return redirect(url_for("home"))


# [NOT IN E3-E7 for the main check and app.run; E7 Task A for the
# create_file calls] Runs only when this file is started directly: makes
# the four data files if they are missing, then starts the website.
if __name__ == "__main__":
    create_file(ATTENDANCE_FILE, ATTENDANCE_HEADINGS)
    create_file(BOOKING_FILE, BOOKING_HEADINGS)
    create_file(TIMETABLE_FILE, TIMETABLE_HEADINGS)
    create_file(REQUEST_FILE, REQUEST_HEADINGS)
    app.run(debug=True)
