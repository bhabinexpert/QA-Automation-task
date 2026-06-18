# Signup Automation : The Authorized Partner

This is a Selenium script that signs up a new partner on
https://authorized-partner.vercel.app/ from start to finish on its own. Nobody
has to type anything while it runs, the email verification code included.

The one thing this site does that makes automation awkward is the email OTP
right after the first step. To get past it without a human, the script grabs a
temporary inbox from Guerrilla Mail and reads the 6 digit code straight off
their API, then types it in.

Submitted by : Bhabin Dulal

## What it does, step by step

1. Opens the landing page and clicks the "Get Started" button to reach the
   register page (it does not jump straight to /register).
2. Ticks the Terms and Conditions box and clicks Continue.
3. Step 1, Set up your Account : fills first name, last name, a fresh email, a
   random phone number, and the password. Country code stays on Nepal by
   default. Then clicks Next.
4. Email verification : reads the 6 digit code from the temporary inbox, types
   it into the boxes and clicks Verify Code. If the site says the code expired,
   it waits for the resend timer, resends, and tries again.
5. Step 2, Agency Details : agency name, role, email, website, address, and
   picks the Region of Operation.
6. Step 3, Professional Experience : years of experience, students per year,
   focus area, success rate, and ticks the chosen Services.
7. Step 4, Verification and Preferences : business registration number,
   preferred country, institution type, certification, and uploads the required
   document. Then clicks Submit.
8. Lands on the /admin dashboard, which is the confirmation that the account was
   created.



## Prerequisites

- Python 3.9 or newer (tested on 3.12).
- Google Chrome installed (any recent stable version, tested on 149).
- Internet access to both the site and `api.guerrillamail.com` (used to read the
  OTP).

You do not need to download ChromeDriver manually. Selenium 4 ships with
Selenium Manager, which finds and downloads the matching driver for you.

## Setup

```bash
pip install selenium
```

That is the only dependency. The exact version used is in `requirements.txt`, so
you can also do:

```bash
pip install -r requirements.txt
```

## How to run

```bash
# normal run, you watch the browser do everything
python signup_automation_script.py



Progress is printed to the terminal as it goes. When it finishes you will see a
line like:

```
RESULT: PASS - signed up as qa....@guerrillamailblock.com / 9895543145
```

Exit code is 0 on success and 1 on failure.

## Test data and accounts

You do not need an existing account. Every run creates a brand new one:

- Email : a fresh temporary address from Guerrilla Mail, generated at runtime.
- Phone : a random valid Nepali mobile number (98 followed by 8 digits),
  generated at runtime so it never clashes with an already registered number.
- Password : Test@1234.

Everything else (names, agency details, dropdown choices, which checkboxes to
tick) is set in the CONFIG block at the top of `signup_automation_script.py`.

## Changing the values

All of it lives in the CONFIG block at the top of the script, and the allowed
options for each dropdown are written next to the variable. A few examples:

- `COUNTRY_DIAL_CODE` : phone country code, default `+977` (Nepal).
- `REGION` : Region of Operation. Options include Nepal, India, Canada,
  Australia, United Kingdom, United States of America and a few more.
- `EXPERIENCE` : "1 year" up to "10+ years".
- `SERVICES` : a list, pick from Career Counseling, Admission Applications,
  Visa Processing, Test Prepration.
- `PREFERRED_COUNTRY` : same option list as Region.
- `INSTITUTION_TYPES` : a list, pick from Universities, Colleges,
  Vocational School, Other.

## Files

- `signup_automation_script.py` : the whole automation, single file.
- `README_execution_steps.md` : this file.
- `requirements.txt` : the one dependency.
- `test_report.pdf` : the test report with results and step screenshots.
- `demo_video.mp4` : a screen recording of one full run.

## If something goes wrong

- Driver/version error on start : update Chrome and run again, Selenium Manager
  will pull the right driver.
- OTP never arrives : your network may be blocking Guerrilla Mail. Allow
  `api.guerrillamail.com` or run from a different connection.
- "mobile number already exists" : just run it again, a new number is generated
  each time.
