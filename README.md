# FocusPlan

**Priority-based GD room booking with attendance tracking**

FocusPlan is a small Flask web app that helps students book group discussion (GD) rooms fairly. It stops double bookings, ranks competing requests by real need instead of "first come, first served", warns when a slot clashes with a class, and shows how many classes a student can still miss while staying at 75% attendance.

> Course project for **Computational Thinking and Programming (2026CSAE100)**, Bennett University, Lecture group G26
> Faculty: Dr. Hardeo Kumar Thakur

---

## Features

| No. | Feature | What it does |
|-----|---------|--------------|
| F1 | Attendance tracker | Calculates attendance % and the number of classes that can still be missed at 75% |
| F2 | Room booking | Saves a booking only if the same room has no overlapping slot on that date |
| F3 | Edit and cancel booking | Edits a booking (re-checking clashes) or cancels it |
| F4 | Priority request ranking | Scores requests by deadline, group size and attendance risk, highest first |
| F5 | Timetable clash checker | Lists a student's classes that overlap a requested slot |
| F6 | CSV storage and validation | Saves all data in CSV files and checks every input before using it |
| F7 | Text report | Creates `FocusPlan_Report.txt` with attendance, bookings and ranked requests |

---

## How it works

**Attendance**
```
percentage = attended / total × 100
safe skips = int(attended / 0.75 − total)      (never below 0)
```
Example: 80 of 100 classes → 80% attendance, 6 safe skips.

**Priority score**
```
score = 50 / (days left until deadline + 1)  +  members × 2  +  attendance risk × 20
```
A nearer deadline, a bigger group and a higher attendance risk (0 to 1) all raise the score.

**Booking clash**
Two slots in the same room on the same date clash if each one starts before the other ends. Back-to-back slots (10:00–11:00 and 11:00–12:00) are allowed.

---

## Project structure

```
FocusPlan/
├── app.py              # all the Python logic and the Flask routes
├── templates/
│   └── index.html      # the dashboard page
├── static/
│   └── style.css       # page styling
├── data/
│   ├── attendance.csv
│   ├── bookings.csv
│   ├── requests.csv
│   └── timetable.csv
├── parts/              # the functions each member wrote before they were combined into app.py
└── README.md
```

---

## How to run

**Requirements:** Python 3 and Flask.

1. **Download the code:** click the green **Code** button → **Download ZIP**, then unzip it, or run:
   ```
   git clone <repository link>
   ```
2. **Open a terminal inside the project folder** (the folder that contains `app.py`).
3. **Install Flask** (only needed once):
   ```
   pip install flask
   ```
4. **Start the app:**
   ```
   python app.py
   ```
5. **Open** <http://127.0.0.1:5000> in your browser.

Press `Ctrl + C` in the terminal to stop the app.

> Run the app from inside the project folder. It reads its data from `data/...` relative to where you start it.

---

## Using FocusPlan

Everything happens on one dashboard page:

1. Fill in one of the four forms (Attendance, Room booking, Priority request, Timetable clash) and press its button.
2. A message at the top says whether it worked or what needs fixing.
3. The tables below update with the saved data.
4. Click **Generate text report** to create `FocusPlan_Report.txt`.

**Sample timetable for the clash checker:** add these lines to `data/timetable.csv` under the heading line:
```
Aarav,Mathematics,2026-12-02,10:00,11:00
Aarav,Physics,2026-12-02,11:00,12:00
```
Checking Aarav on 02/12/2026 from 10:30 to 11:30 then shows: *Timetable clash with: Mathematics, Physics*.

---

## Input validation

Every input is checked before it is saved. Examples of what gets refused, each with a clear message:

- an invalid date such as `2026-13-45`
- an end time before the start time
- letters where a number is needed
- more classes attended than held (11 of 10)
- an attendance risk above 1, or a group of 0 members
- a booking that overlaps an existing one in the same room

We tested the final code with 20 test cases, and all 20 passed. The full table is in our project file.

---

## Known limitations

- Dates are checked for day 1–31 but not for each month's length. The browser's date picker blocks dates like 31 February, but a date typed into a CSV file by hand is not re-checked.
- Room names are matched exactly, so `GD-01` and `gd-01` count as different rooms.
- The ranking suggests an order; it does not assign rooms automatically.

---

## Built with

- **Python 3**: all the logic (functions, lists, dictionaries, loops, string methods)
- **Flask**: connects the HTML forms to the Python functions
- **HTML and CSS**: the dashboard (no JavaScript)
- **CSV files**: data storage

---

## Team

| Name | Roll No. | GitHub | Role |
|------|----------|--------|------|
| Avani Jha | S26CSEU0575 | avanijha-007 | Team Leader, Priority engine |
| Anvesha Gupta|S26CSEU0582  | anveshaaa11 | Attendance module |
| Ansh Jain | S26CSEU0578 | Anshjain111 | Room booking module |
| Abhay Rajawat | S26CSEU0574 | rajawatabhay027-cyber
rajawatabhay027-cyber | CSV storage and validation |
| Dev Rastogi | S26CSEU0581 | devrastogi214-afk | Report, testing and documentation |



