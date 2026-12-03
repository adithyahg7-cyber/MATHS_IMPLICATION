# Library Fine & Book Recommendation Simulator

A green-themed, full-stack library simulator built with **Python Flask, SQLite, HTML, CSS and JavaScript**. It demonstrates the Discrete Mathematics topics requested for the project: propositional logic, set operations, relations and functions.

## Features
- Dashboard with book, student, issue and fine statistics
- Book catalogue and add-book form
- Issue and return workflow
- Fine calculator (14-day loan period; ₹5 per overdue day)
- Genre recommendations using set intersection
- Union, intersection and difference visualized for two students
- Relation/function checker for student → currently issued book
- Issue history

## Requirements
- Python 3.9 or later
- Internet is not required after installing Flask

## Setup on Windows (PowerShell)
1. Extract the ZIP file.
2. Open the extracted folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:
   `.\.venv\Scripts\activate.bat`

5. Install Flask:

   ```powershell
   py -m pip install -r requirements.txt
   ```

6. Start the website:

   ```powershell
   py app.py
   ```

7. Open the local address shown in the terminal, usually:
   `http://127.0.0.1:5000`

## Setup on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Demo data and assumptions
- Students: S01–S04
- Books: B101–B108
- Loan period: 14 days
- Fine: ₹5 per overdue day
- A book with a blank return date is currently issued.
- The Function Lab uses all registered students as its domain. The mapping is a function only if each student has exactly one currently issued book.
- The initial sample deliberately gives S01 two current books, so the function check reports **NOT A FUNCTION**. Return one of S01's books to change the mapping and observe the result.

## Reset demo data
Use the **Reset demo data** button on the dashboard to restore the original sample records.

## Database
The SQLite database (`library.db`) is created automatically on first run. To start with a fresh database, stop the server, delete `library.db`, and run `py app.py` again.

## Important before submission
- Replace sample data with your group's chosen demonstration data if needed.
- Capture screenshots from your own running website.
- Add group members, class and institution details to your project report.
- If AI tools were used, include the prompts actually used by your group and be ready to explain every part of the project.
- This is a classroom demo. Before public deployment, set a strong secret key, turn off Flask debug mode, and add authentication/authorization.


## Discrete Mathematics & SRS Mapping
For the complete Software Requirements Specification (SRS)—including formal definitions for Propositional Logic fine rules, Set Operations ($A \cap B$, $A \cup B$, $A \setminus B$), and Function Axiom checks ($f: \text{Students} \rightarrow \text{Currently Issued Books}$)—see **`REQUIREMENTS.md`** included in this folder.


## Chanakya University branding
Add two images to `static/img/` (see `static/img/README.txt`): `chanakya-logo.png` (website logo) and `library-bg.jpg` (library photo used as background). Four extra modules (Logic, Sets, Relations & Functions, Graphs & Counting) are listed in `REQUIREMENTS.md` section 5.
