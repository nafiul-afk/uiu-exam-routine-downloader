#  UIU Exam Routine Downloader

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)](https://github.com/yourusername/uiu-exam-routine-downloader)

> Automatically fetch your exam routine from [examcon.uiu.ac.bd](https://examcon.uiu.ac.bd) and save it as a clean, formatted PDF — with a single command.

---

## Features

-  Logs in using your UCAM credentials
-  Extracts your full exam schedule table
-  Saves a clean landscape PDF in the same folder
-  Timestamp in filename — no overwriting old files
-  Works on Windows, macOS, and Linux

---

##  Requirements

- Python 3.10 or higher
- Internet connection

Install dependencies:

```bash
pip install -r requirements.txt
```

Or manually:

```bash
pip install requests beautifulsoup4 reportlab
```

---

##  Setup

Clone the repository:

```bash
git clone https://github.com/nafiul-afk/uiu-exam-routine-downloader.git
cd uiu-exam-routine-downloader
```

Open `uiu_exam_routine.py` and edit these two lines:

```python
STUDENT_ID    = "id"          # ← your Student ID
UCAM_PASSWORD = "pass"  # ← your UCAM password
```

---

##  Usage

```bash
python uiu_exam_routine.py
```

The PDF will be saved in the same folder:

```
exam_routine_*.pdf
```

---

##  Project Structure

```
uiu-exam-routine-downloader/
├── uiu_exam_routine.py   ← main script
├── requirements.txt      ← dependencies
├── README.md           
└── exam_routine_*.pdf    ← generated after running
```

---

##  Output

The generated PDF is a landscape-format table containing:

| Column | Description |
|---|---|
| Dept | Your department |
| C. Code | Course code |
| Section | Your section |
| Course Title | Full name of the course |
| Exam Date | Date of the exam |
| Time | Start and end time |
| Room | Room number(s) and seat range |

---

##  Troubleshooting

**"Cannot reach the site"**
Check your internet connection or try again — the server may be temporarily down.

**"Login may have failed"**
Double-check your Student ID and UCAM password. Make sure you can log in manually at [examcon.uiu.ac.bd](https://examcon.uiu.ac.bd) first.

**"No exam data found"**
Your routine may not be published yet for the current semester.

---

##  Disclaimer

This tool is for personal use only. Your credentials are never stored or sent anywhere other than the official UIU exam portal. Use responsibly.

---
