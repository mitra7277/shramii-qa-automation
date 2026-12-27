# Sauce Demo | QA automation

Mitranjan Kumar · Python 3.13.7 · Playwright 1.66.1 · installed Google Chrome

From the repository root in Windows PowerShell, with Python 3.13, Chrome and internet access available, run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe login_tests.py
```

On macOS or Linux use python3 to create the environment and .venv/bin/python for the last two commands. Leave PLAYWRIGHT_CHANNEL unset for Chrome. No separate Chromium download is needed.

## Task 6

Each test uses a fresh headless context on https://www.saucedemo.com/ with public demo data. Standard login must open inventory and display Products. The locked account and incorrect password must stay on the login URL and match the complete respective error text in login_tests.py. Expect three tests and OK. A failed assertion or setup error gives a nonzero exit code. Check Chrome installation and site connectivity for launch or navigation errors.

## Optional Task 3 evidence

Run `.\.venv\Scripts\python.exe capture_evidence.py` separately. It compares standard_user and problem_user in fresh contexts for images, Backpack details, ascending prices, Jacket cart contents and checkout. It writes full-page PNGs and observations.json under evidence/ and replaces matching files on rerun. Save previous runs first. Review screenshots and values manually for execution errors and differences. A difference alone does not establish a defect. Mobile uses touch and a 390 x 844 viewport on desktop Chrome. No real handset or order submission is involved.

AI assisted with test design, implementation, execution and documentation.
