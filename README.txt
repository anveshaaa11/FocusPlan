FOCUSPLAN - HOW TO RUN

Files:
- app.py: Python backend and all project calculations
- templates/index.html: website structure
- static/style.css: website design
- data/: CSV files are created automatically when the program starts
- FocusPlan_Report.txt: generated when you click "Generate text report"

Requirements:
1. Install Python 3.
2. Install Flask once:
   python -m pip install flask
3. Open a terminal in the FocusPlan_Web folder.
4. Run:
   python app.py
5. Open the local address shown in the terminal (usually http://127.0.0.1:5000).

IMPORTANT:
- No JavaScript is used. The forms submit directly to Python routes.
- Flask is the connector between the browser and Python. The project calculations
  themselves are written in ordinary Python functions.
- The timetable clash checker reads data/timetable.csv. Add rows under:
  student,subject,date,start,end
  Use dates like 2026-11-30 and times like 10:00 and 11:00.
- The attendance risk field for priority requests is a number from 0 to 1.
  Example: 0.8 means high attendance risk.
- This is a local student project prototype, not a public booking service.

Syllabus note:
The Python logic uses functions, variables, lists, dictionaries, loops, conditions,
CSV file handling, text file writing, datetime and try/except. Flask is an extra
web framework used only to connect HTML forms to the Python functions. Confirm
with your instructor that Flask is permitted before submitting it as a syllabus-only
implementation.

Booking management: use the editable fields under Confirmed bookings to change a booking, then select Save changes. Select Cancel booking to remove it. The system checks for room/time conflicts before saving an edit.
