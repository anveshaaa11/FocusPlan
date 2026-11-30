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
