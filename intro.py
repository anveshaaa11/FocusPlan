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
