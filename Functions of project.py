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
