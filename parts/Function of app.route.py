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
