# Signup automation for https://authorized-partner.vercel.app/
#
# Fills the whole partner signup by itself, including the email OTP. The code is
# read from a throwaway Guerrilla Mail inbox so nobody has to type anything.
#
# Change the values you want in the CONFIG section below, then run:
#   python signup_automation_script.py
#   python signup_automation_script.py --headless

import os
import re
import sys
import json
import time
import random
import urllib.parse
import urllib.request

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


#Configurations Variables
SITE = "https://authorized-partner.vercel.app"

FIRST_NAME = "Bhabin"
LAST_NAME = "Dulal"
PASSWORD = "Test@1234"

# Phone country code. Default Nepal. Examples: +977 Nepal, +91 India, +1 USA.
COUNTRY_DIAL_CODE = "+977"
PHONE_START = "98" # Nepali mobiles start with 98; rest is random

AGENCY_NAME = "Bhabin Education Consultancy"
ROLE_IN_AGENCY = "Director"
AGENCY_WEBSITE = "www.example.com" # the field already shows "https://"
AGENCY_ADDRESS = "Kathmandu, Nepal"
# Region options: Australia, Canada, France, India, Nepal, New Zealand,
# Pakistan, United Kingdom, United States of America
REGION = "Nepal"

# Experience options: "1 year" ... "9 years", "10+ years"
EXPERIENCE = "3 years"
STUDENTS_PER_YEAR = "50"
FOCUS_AREA = "Undergraduate admissions to Canada"
SUCCESS_RATE = "90"
# Service options: Career Counseling, Admission Applications, Visa Processing, Test Prepration
SERVICES = ["Career Counseling", "Admission Applications"]

BUSINESS_REG_NO = "REG-123456"
PREFERRED_COUNTRY = "Canada" # same options as REGION
# Institution options: Universities, Colleges, Vocational School, Other
INSTITUTION_TYPES = ["Universities"]
CERTIFICATION = "ICEF Certified Education Agent"
DOC_FILE = "sample_document.png"  # required upload (made automatically)

# How slow to go. Bigger number = slower, so page changes are easier to watch.
PAUSE = 1.5



# email inbox (to read the OTP)
def guerrilla(params):
    """Call the Guerrilla Mail API and return the JSON response."""
    url = "https://api.guerrillamail.com/ajax.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def make_inbox():
    """Create a fresh, empty inbox. Returns (email_address, session_id)."""
    session = guerrilla({"f": "get_email_address", "lang": "en"})
    sid = session["sid_token"]
    # Pick a long random name so the inbox is empty (short names are shared).
    name = "qa" + "".join(random.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(14))
    renamed = guerrilla({"f": "set_email_user", "email_user": name, "lang": "en", "sid_token": sid})
    return renamed["email_addr"], sid


def get_code(sid, after):
    """Wait up to 90s for the newest email and return its 6 digit code."""
    end = time.time() + 90
    while time.time() < end:
        inbox = guerrilla({"f": "check_email", "seq": 0, "sid_token": sid})
        mails = [m for m in inbox.get("list", []) if int(m.get("mail_timestamp", 0)) >= after - 2]
        mails.sort(key=lambda m: int(m["mail_timestamp"]), reverse=True)
        for m in mails:
            full = guerrilla({"f": "fetch_email", "email_id": m["mail_id"], "sid_token": sid})
            text = re.sub(r"<[^>]+>", " ", m.get("mail_subject", "") + " " + full.get("mail_body", ""))
            found = re.findall(r"\b(\d{6})\b", text)
            if found:
                return found[0]
        time.sleep(3)
    return None


# small page helpers
def pause():
    """Short wait so each action is visible on screen."""
    time.sleep(PAUSE)


def fill(field_name, value):
    """Type a value into the input that has this name."""
    box = wait.until(EC.presence_of_element_located((By.NAME, field_name)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", box)
    box.clear()
    box.send_keys(value)
    time.sleep(0.3)


def click_button(text):
    """Click a button by its visible text."""
    btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='%s']" % text)))
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
    btn.click()
    pause()


def pick_dropdown(value):
    """Open the dropdown and click the option that equals `value`.
    The Region/Country dropdowns are a popup list with searchable rows;
    the Experience dropdown is a normal listbox. This handles both."""
    driver.find_element(By.XPATH, "//button[@role='combobox']").click()
    end = time.time() + 8
    while time.time() < end:
        rows = driver.find_elements(By.XPATH, "//div[@role='dialog']//div[contains(@class,'cursor-pointer')]")
        rows += driver.find_elements(By.CSS_SELECTOR, "[role='option']")
        for row in rows:
            if row.is_displayed() and row.text.strip() == value:
                driver.execute_script("arguments[0].click();", row)
                time.sleep(0.4)
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                return
        time.sleep(0.4)
    raise RuntimeError("could not pick '%s' from the dropdown" % value)


def check(label):
    """Tick the checkbox that sits next to this label text."""
    path = "//button[@role='checkbox'][parent::div[contains(normalize-space(.), \"%s\")]]" % label
    boxes = driver.find_elements(By.XPATH, path)
    if boxes:
        driver.execute_script("arguments[0].click();", boxes[0])
        time.sleep(0.2)


def make_doc():
    """Create a tiny png to upload if it is not already there."""
    path = os.path.abspath(DOC_FILE)
    if not os.path.exists(path):
        import base64
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
        open(path, "wb").write(png)
    return path


# the signup steps 
def open_register():
    print("opening landing page")
    driver.get(SITE + "/")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    pause() # let the landing page show for a moment
    # reach /register by clicking the button, not by typing the URL
    driver.find_element(By.XPATH, "//a[normalize-space()='Get Started']").click()
    wait.until(EC.url_contains("/register"))
    pause()# let the register page settle so the jump is visible


def accept_terms():
    wait.until(EC.element_to_be_clickable((By.ID, "remember"))).click()
    click_button("Continue")


def set_country_code():
    # Nepal is already selected, so only change it if asked for something else.
    if COUNTRY_DIAL_CODE == "+977":
        return
    driver.find_element(By.XPATH, "//button[@role='combobox']").click()
    time.sleep(1)
    for opt in driver.find_elements(By.CSS_SELECTOR, "[role='option']"):
        if opt.is_displayed() and COUNTRY_DIAL_CODE in opt.text:
            driver.execute_script("arguments[0].click();", opt)
            return


def step1_account(email, phone):
    print("step 1: account details")
    wait.until(EC.presence_of_element_located((By.NAME, "firstName")))
    set_country_code()
    fill("firstName", FIRST_NAME)
    fill("lastName", LAST_NAME)
    fill("email", email)
    fill("phoneNumber", phone)
    fill("password", PASSWORD)
    fill("confirmPassword", PASSWORD)
    click_button("Next")


def verify_email(sid):
    print("step 1b: email verification")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[maxlength='6']")))
    for _ in range(3):
        code = get_code(sid, after=int(time.time()) - 30)
        if code:
            print("  got code", code)
            box = driver.find_element(By.CSS_SELECTOR, "input[maxlength='6']")
            box.click()
            box.send_keys(code)
            time.sleep(0.4)
            click_button("Verify Code")
            time.sleep(3)
            page = driver.find_element(By.TAG_NAME, "body").text.lower()
            if "expired" not in page and "invalid" not in page:
                print("  verified")
                return
        # code missing or rejected: wait for resend, click it, try again
        print("  retrying the code")
        resend_end = time.time() + 90
        while time.time() < resend_end:
            link = driver.find_elements(By.XPATH, "//button[contains(., 'Resend')]")
            if link and link[0].is_enabled() and "in" not in link[0].text.lower():
                driver.execute_script("arguments[0].click();", link[0])
                break
            time.sleep(2)
    raise RuntimeError("email verification failed")


def step2_agency(email):
    print("step 2: agency details")
    wait.until(EC.url_contains("step=details"))
    wait.until(EC.presence_of_element_located((By.NAME, "agency_name")))
    time.sleep(1)
    fill("agency_name", AGENCY_NAME)
    fill("role_in_agency", ROLE_IN_AGENCY)
    fill("agency_email", email)
    fill("agency_website", AGENCY_WEBSITE)
    fill("agency_address", AGENCY_ADDRESS)
    pick_dropdown(REGION)
    click_button("Next")
    time.sleep(3)


def step3_experience():
    print("step 3: professional experience")
    wait.until(EC.presence_of_element_located((By.NAME, "number_of_students_recruited_annually")))
    time.sleep(1)
    pick_dropdown(EXPERIENCE)
    fill("number_of_students_recruited_annually", STUDENTS_PER_YEAR)
    fill("focus_area", FOCUS_AREA)
    fill("success_metrics", SUCCESS_RATE)
    for service in SERVICES:
        check(service)
    click_button("Next")
    time.sleep(3)


def step4_preferences():
    print("step 4: verification and preferences")
    wait.until(EC.presence_of_element_located((By.NAME, "business_registration_number")))
    time.sleep(1)
    fill("business_registration_number", BUSINESS_REG_NO)
    pick_dropdown(PREFERRED_COUNTRY)
    for kind in INSTITUTION_TYPES:
        check(kind)
    fill("certification_details", CERTIFICATION)
    driver.find_element(By.CSS_SELECTOR, "input[type='file']").send_keys(make_doc())
    time.sleep(2)
    click_button("Submit")


# This is the main method:
def main():
    # driver and wait are used by all the helper functions above, so we make
    # them global here once the browser is open.
    global driver, wait

    # 1. Start the Chrome browser.
    # --start-maximized so the form is fully visible.
    # Add --headless on the command line to run with no window.
    options = Options()
    options.add_argument("--start-maximized")
    if "--headless" in sys.argv:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 20)   # max 20s to wait for any element

    # 2. Prepare the test data for this run.
    # A fresh disposable email (to read the OTP) and a random phone number
    # so we never clash with an account that already exists.
    email, sid = make_inbox()
    phone = PHONE_START + "".join(random.choice("0123456789") for _ in range(8))
    print("email:", email)
    print("phone:", phone)

    # 3. Walk through the signup, one page at a time.
    try:
        open_register() # landing page -> click Get Started -> register
        accept_terms()  # tick Terms & Conditions -> Continue
        step1_account(email, phone) # name, email, phone, password -> Next
        verify_email(sid) # read the emailed code and submit it
        step2_agency(email) # agency details + region -> Next
        step3_experience() # experience, services -> Next
        step4_preferences() # preferences + document upload -> Submit

        # 4. We are done when the site moves us to the /admin dashboard.
        wait.until(EC.url_contains("/admin"))
        time.sleep(4) # stay on the dashboard so it can be seen
        print("RESULT: PASS - signed up as", email, "/", phone)

    except Exception as error:
        # If any step fails, say what went wrong instead of crashing silently.
        print("RESULT: FAIL -", error)

    finally:
        # 5.Close the browser at the end.
        time.sleep(2)
        driver.quit()


if __name__ == "__main__":
    main()
