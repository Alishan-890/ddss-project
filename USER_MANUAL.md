# DDSS — End-User Manual

**Dawood Data Science Society — Members & Volunteer Registration System**
Department of Data Science, Dawood University of Engineering and Technology (DUET), Karachi
*"Inspire · Analyze · Innovate"*

---

## 1. About This Manual

This manual explains how to use the DDSS application for every type of user:

| User | Needs a login? | What they do |
| :--- | :--- | :--- |
| **Student** | No | Open a currently-open event form and submit a volunteer or attendee application. |
| **Cabinet Member** (9 accounts) | Yes | Review submissions, mark attendance, assign volunteer tasks, create events, and download reports. |
| **Administrator** (1 account) | Yes | Everything cabinet members can do, plus full control of forms, members, accounts, data, and system exports. |

Read **Section 3** if you are a student, **Section 5** if you are a cabinet member, and **Section 6** if you are the administrator.

---

## 2. Getting Started

### 2.1 Opening the application

The system has two parts that run together:

- **Application (what you use):** `http://127.0.0.1:8501`
- **API server (runs in the background):** `http://127.0.0.1:8000`

Open the application address in your web browser. Every page shows the DUET logo (left), the title (center), and the DDSS logo (right).

### 2.2 Signing in (Cabinet & Admin only)

1. On the home page, open the **"Cabinet & Admin Login"** tab.
2. Enter your **username** and **password**.
3. Click **Sign In to Portal**.

Students do **not** log in — they use the public **"Student Registration Portal"** tab directly.

### 2.3 Default accounts

> These are the pre-created accounts. For real use, the administrator should reset the passwords after first login.

| Username | Password | Role | Title |
| :--- | :--- | :--- | :--- |
| `admin` | `AdminPassword@123` | Admin | Lead Administrator |
| `president` | `President@123` | Cabinet | President |
| `vp` | `VicePres@123` | Cabinet | Vice President |
| `gensec` | `GenSec@123` | Cabinet | General Secretary |
| `treasurer` | `Treasurer@123` | Cabinet | Treasurer |
| `eventmgr` | `EventMgr@123` | Cabinet | Event Manager |
| `mediahead` | `MediaHead@123` | Cabinet | Media Head |
| `techhead` | `TechHead@123` | Cabinet | Technical Head |
| `mktghead` | `MktgHead@123` | Cabinet | Marketing Head |
| `dischead` | `DiscHead@123` | Cabinet | Discipline Head |

> **Note on cabinet access:** All 9 cabinet members share the **same** dashboard and the **same** permissions. The title (President, Media Head, etc.) is a label only — it does not grant extra access. Only the single Admin account has elevated control.

### 2.4 Signing out

Use the **Logout** control in the sidebar. For security, sessions also end if the API server is restarted — simply sign in again.

---

## 3. Student Guide — Submitting an Application

Students register for an event as a **Volunteer** (Form 1) or an **Attendee** (Form 2).

### 3.1 Steps

1. Open the **Student Registration Portal** tab.
2. From **"Select an Event Registration Form"**, choose the form you want.
   - If the form is open, you will see a green **OPEN FOR REGISTRATION** banner and the form fields.
   - If it is closed or not yet open, you will see a message such as *"This form is closed"* or *"Opens on …"* and you cannot submit.
3. Fill in all fields (all are required):

| Field | Rule |
| :--- | :--- |
| **Candidate Full Name** | Letters and spaces only, 3–60 characters. |
| **Roll Number** | Format like `25F-DS-052` (Batch–Department–Serial). Automatically converted to uppercase. |
| **Pakistani Phone Number** | `03XXXXXXXXX` or `+923XXXXXXXXX`. |
| **Department** | Choose from the dropdown. |
| **University Email** | Your DUET student email, e.g. `25f-ds-076@students.duet.edu.pk`. The roll number inside the email must match your Roll Number field. |
| **ID Card Picture** | A clear photo of your DUET student ID. **JPG, JPEG, or PNG only. Maximum 80 KB.** |

4. Click **Submit Application**.
5. On success you receive a **Reference Number** (for example `VOL-…` for volunteers or `ATN-…` for attendees). **Save this number.** Your application now waits in the review queue.

### 3.2 Rules you should know

- **One application per roll number, per form.** A second attempt on the same form is rejected.
- **Allowed-list forms:** Some forms accept only roll numbers on the society's approved list. If your roll is not listed for such a form, you will see a clear message. Other forms are open to any valid roll number.
- **Image limits:** Files over 80 KB, or files that are not real JPG/JPEG/PNG images, are rejected with an error. Compress or re-save your photo if needed.
- **Privacy:** Your ID card image is private and can be viewed only by the administrator and cabinet members.

---

## 4. Understanding the Review Flow

Every submission moves through a **First-In, First-Out (FIFO) queue**:

```
Student submits  →  Status: PENDING (enters queue)  →  Cabinet/Admin reviews oldest first  →  APPROVED or REJECTED
```

Submissions are always reviewed in the order they arrived — the earliest applicant is reviewed first.

---

## 5. Cabinet Member Guide

After signing in, a cabinet member sees the **Cabinet Dashboard** with a welcome banner showing their name and title, plus overview statistics. The dashboard has six tabs.

### 5.1 FIFO Queue Processor
- Shows the **next pending submission** at the front of the queue and the current queue depth.
- Click **Approve** or **Reject** to process the oldest submission. The queue then advances to the next one.

### 5.2 Registrations (DSA Search & Sort)
- View volunteer, attendee, and registration records.
- **Search** by a field (name, roll number, department, event, status) using **Linear** or **Binary** search. The result shows which algorithm ran and how many comparisons it took.
- **Sort** by any key using **Insertion Sort** or **Merge Sort**. The result shows the algorithm name and the time taken.

### 5.3 Mark Attendance
- Select an event, enter the student's roll number, choose the role (Attendee/Volunteer) and status (Present/Absent), and record it.
- The event's current attendance list is shown below the form.

### 5.4 Volunteer Tasks
- Assign a task to a volunteer for a chosen event (for example "Registration desk").
- View and update the status of existing assignments.

### 5.5 Events & Member History
- **Find Events by Date:** enter a date to run a **binary search** over the date-sorted event list; it reports the matching events and the comparison count.
- **Member Participation History:** enter a roll number to see every event that student took part in (read from that member's participation record).

### 5.6 Event Reports
- Download the master `records.xlsx` workbook and the registrations CSV.

### 5.7 What cabinet members cannot do
Cabinet members **cannot** delete data, create or change forms, manage accounts, undo actions, or access the audit log and full system exports. Those are administrator-only (see Section 6). Attempting a restricted action is blocked by the server.

---

## 6. Administrator Guide

The administrator has full control. The **Admin Dashboard** has six tabs.

### 6.1 System Overview
Totals for members, volunteers, events, forms (open/closed), registrations (pending/approved/rejected), and attendance, with summary charts.

### 6.2 Form Management
Create and control the two form types (Volunteer, Attendee) for each event.

**To create a form:**
1. Expand **Create New Event Form** (an event must exist first).
2. Choose the event, form type, optional max seats, and optional open/close date-times.
3. Type the **Form Description** shown to students.
4. Set **Open immediately** on or off.
5. Set **"Only students on the allowed roll list can submit"**:
   - **Ticked (default):** only roll numbers in `allowed_roll_numbers.csv` may submit — use for members-only events.
   - **Unticked:** any valid-format roll number may submit — use for events open to everyone.
6. Click **Create Form**.

**For each existing form you can:**
- Toggle **Open/Close** with one click.
- Toggle **Open to Everyone / Restrict to Roll List**.
- **Delete** the form.

> Forms also open and close automatically based on the date-times you set — the server checks the current time on every request.

### 6.3 All Data & DSA Engine
- View, search, sort, add, edit, approve/reject, and delete records across datasets (Members, Volunteers, Attendees, Events, Attendance, Assignments, Cabinet Accounts).
- **Find Events by Date** (binary search on the sorted event list).
- Inspect a member's **Participation History**.
- View a student's **ID card image**.

### 6.4 Cabinet Management
Add, edit, deactivate, and reset passwords for the 9 cabinet accounts, and edit their names and titles.

### 6.5 Allowed Roll Numbers
- See the current list of approved roll numbers.
- **Upload a CSV** to replace the list. Only correctly-formatted roll numbers are accepted; invalid rows are skipped.

> This list is enforced only for forms that have the allowed-list requirement switched on (see 6.2).

### 6.6 Audit & Download Center
- **Download per-event Excel** (the event's data is cleared after download — read the on-screen warning).
- Download the master `records.xlsx`, the ID-card images (ZIP), the activity log, and a JSON backup.
- View the continuous **audit log** of all actions.
- **Undo Last Action:** reverses the most recent add/edit/delete using a Last-In-First-Out (LIFO) stack. The button shows the current undo depth.

---

## 7. Running the Application (for the person hosting it)

### 7.1 One-time setup
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 7.2 Start both services
```powershell
python run_all.py
```
Then open `http://127.0.0.1:8501` in your browser.

**Alternative — two terminals:**
```powershell
# Terminal 1 (backend)
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2 (frontend)
streamlit run frontend/app.py --server.port 8501
```

### 7.3 Stopping
Press **Ctrl+C** in the terminal(s).

---

## 8. Troubleshooting

| Message / Problem | Cause | What to do |
| :--- | :--- | :--- |
| **"Invalid or missing authentication credentials"** | Your session ended (often after the server restarted). | Sign in again. |
| **"This form is closed" / "Opens on …"** | The form is not currently open. | Wait until it opens, or ask the admin to open it. |
| **"Image must be 80 KB or smaller"** | ID card file is too large. | Compress or re-save the image under 80 KB. |
| **"Invalid file type" / "not a valid or readable image"** | File is not a real JPG/JPEG/PNG. | Upload a genuine image in an accepted format. |
| **Roll number not accepted** | Wrong format, or not on the allowed list for a restricted form. | Check the format (e.g. `25F-DS-052`); contact the cabinet if you believe your roll should be listed. |
| **"already been submitted for the selected form"** | One submission per roll per form. | You have already applied to this form. |
| **"records.xlsx is open or locked"** | The data file is open in Excel. | Close Excel and try again. |
| **Page is slow or times out** | Backend not running, or heavy load. | Confirm the API server is running on port 8000; reload the page. |

---

## 9. Quick Reference

| Item | Value |
| :--- | :--- |
| Application URL | `http://127.0.0.1:8501` |
| API server URL | `http://127.0.0.1:8000` |
| ID card image | JPG / JPEG / PNG, max **80 KB** |
| Roll number example | `25F-DS-052` |
| University email example | `25f-ds-052@students.duet.edu.pk` |
| Review order | FIFO queue (oldest first) |
| Undo | LIFO stack (admin only) |
| Dashboards | Admin dashboard + a single shared Cabinet dashboard |

---

*Department of Data Science · Dawood University of Engineering and Technology (DUET), Karachi*
