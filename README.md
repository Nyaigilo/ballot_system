# Suba South TVC — Ballot Generation System

A simple Flask web app for creating and printing student election ballot papers.

## Features
- Add election positions (with optional running mate requirement)
- Register candidates with photo upload
- President / any position can require a running mate (shown as a pair on the ballot)
- Live ballot preview with print button
- Data stored in a local JSON file (no database setup needed)

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
http://localhost:5000
```

## Workflow
1. **Positions** → Add "President" (tick "Requires Running Mate"), "Secretary General", "Academics", etc.
2. **Candidates** → Fill in name, department, year, motto, photo. If position needs a running mate, the form shows extra fields automatically.
3. **Ballot Preview** → Review the ballot paper then click **Print**.

## File Structure
```
ballot_system/
├── app.py              ← Flask app
├── data.json           ← Auto-created on first save
├── requirements.txt
├── static/
│   └── uploads/        ← Candidate photos stored here
└── templates/
    ├── base.html
    ├── index.html
    ├── positions.html
    ├── candidates.html
    └── ballot.html
```
