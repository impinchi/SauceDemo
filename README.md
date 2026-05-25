# SauceDemo Purchase Journey — Automated Regression Suite

A Python + Selenium test automation framework that covers the standard purchase journey on [saucedemo.com](https://www.saucedemo.com/), built for the InsideData case-study assessment (Task 1, Path B1).

The suite is built on the **Page Object Model**, uses **explicit waits**, and follows the project's `python-standards` and `selenium-chrome` rules.

---

## What it covers

| Test | Path | Why it matters |
|---|---|---|
| `test_successful_purchase_journey` | login → add item → cart → checkout → finish | The headline happy path: proves the journey end-to-end |
| `test_locked_out_user_cannot_log_in` | login attempt with `locked_out_user` | Negative case that also detects shared-account contention |
| `test_checkout_requires_postal_code` | login → checkout → submit blank postal code | Form-validation negative case with a meaningful assertion |

See `docs/part_a_answers.md` for the readiness write-up (Part A).

---

## Project layout

```
.
├── docs/
│   └── part_a_answers.md         # Part A — readiness and judgement
├── pages/                        # Page Object Model
│   ├── __init__.py
│   ├── base_page.py              # Shared wait + interaction helpers
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   ├── checkout_page.py
│   └── checkout_complete_page.py
├── tests/
│   ├── conftest.py               # Headless-Chrome driver fixture
│   └── test_purchase_journey.py  # The three scenarios above
├── requirements.txt
└── README.md
```

---

## Prerequisites

- Python 3.10 or newer
- Google Chrome installed (Selenium Manager will fetch the matching `chromedriver` automatically — no manual driver setup needed)

---

## Setup

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

---

## Running the tests

Run the full purchase-journey suite (headless by default):

```bash
pytest tests/test_purchase_journey.py -v
```

Run a single test:

```bash
pytest tests/test_purchase_journey.py::test_successful_purchase_journey -v
```

Run with a visible browser (useful for debugging locally):

```bash
pytest tests/test_purchase_journey.py -v --headed
```

Produce an HTML report:

```bash
pytest tests/test_purchase_journey.py --html=report.html --self-contained-html
```

---

## Execution evidence

On a clean run against `https://www.saucedemo.com` you should see three passing tests:

```
tests/test_purchase_journey.py::test_successful_purchase_journey PASSED
tests/test_purchase_journey.py::test_locked_out_user_cannot_log_in PASSED
tests/test_purchase_journey.py::test_checkout_requires_postal_code PASSED
```

When a test fails, the driver fixture quits the browser cleanly and pytest's standard traceback identifies the failing assertion and locator.

---

## Design notes

- **Locators:** Every locator is a `data-test` attribute exposed by SauceDemo (e.g. `data-test="username"`). These are the most stable hooks available and immune to text or layout changes.
- **Waits:** No `time.sleep()` anywhere — every interaction is gated on an `expected_condition` via `WebDriverWait` (default 10s, longer on the slowest navigation).
- **React-aware typing:** SauceDemo's checkout form uses React-controlled inputs. In a small fraction of runs, headless Chrome's `send_keys` leaves the value visually correct but does not flip React's `_valueTracker`, so the form submits with an empty field. `BasePage.type_text` verifies the resulting value after each call and falls back to a native value-setter that resets the tracker and dispatches a proper `input` event. The plain keystroke path is tried first so we still exercise real user input on the happy day.
- **Click verification:** Navigation clicks (Continue, Finish) use `click_and_wait_for_url_change`, which retries the click via a JavaScript click if the standard click did not produce navigation within a short window. Negative-case clicks use the same pattern with an error-banner predicate.
- **Failure artefacts:** A `pytest_runtest_makereport` hook + driver fixture writes a PNG screenshot to `screenshots/<test_name>.png` whenever a test fails, which is the minimum diagnostic gate described in `docs/part_a_answers.md`.
- **Headless by default:** CI-friendly out of the box; `--headed` flips it for local debugging.
- **Strict scope:** The suite covers exactly what was asked for. It is deliberately *not* parameterised across browsers, users, or products — see `docs/part_a_answers.md` for the rationale.
