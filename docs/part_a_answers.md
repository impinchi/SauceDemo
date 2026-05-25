# Part A — Automation Readiness and Judgement

## 1. Questions I would ask before starting automation

Before writing a single line of code, I would seek clarity on the following five areas. Each one directly impacts whether automation can be trusted to give a reliable green/red signal.

### Journey clarity
- Is the partial journey provided (login → select products → add to cart → checkout → enter details → finish → confirm purchase) the only flow in scope for week one, or are variants (guest checkout, multiple items, discount codes, removing items mid-flow) also expected?
- What is the **definition of "pass"** for each step? For example, must the order confirmation page show a specific order number, or is the success header sufficient?

### Test data and accounts
- The site exposes shared, well-known accounts (`standard_user`, `locked_out_user`, `problem_user`, `performance_glitch_user`). Are these accounts **shared with other teams** that may be running tests at the same time?
- Can the team **provision dedicated automation accounts** so that we don't fight other testers for the same login? The conversation already flags that "test users stop working" — that's almost certainly contention or a rate-limit on the shared pool.
- Is there a way to **reset cart and session state** between runs (an API, a teardown endpoint, or simply logging out)? SauceDemo persists the cart in `localStorage`, so a stale cart from a previous run will make later assertions lie.

### Environment stability
- How often is the environment redeployed, and is there a **release calendar** or a webhook we can subscribe to? "We deploy quite often. There is a release note sometimes, but not always" is the single biggest risk to scheduled runs.
- Is the test site **shared with manual testers and other teams**? If yes, can we get a dedicated environment (or at least a dedicated time window) for the nightly run?
- Are there known **performance windows** (e.g. a slow user used for chaos testing) we should avoid or explicitly target?

### Expected outcomes and acceptance criteria
- What is the **acceptable flake rate**? 0% is unrealistic on a shared environment; 1–2% on retry might be acceptable.
- What **evidence** must each run produce? Screenshots on failure, HAR files, console logs, video?
- Who **owns triage** when a scheduled run fails overnight, and what is the SLA for fixing or quarantining a flaky test?

### Release and change visibility
- Can the dev team commit to **stable `data-test` attributes** on automation-critical elements (login fields, add-to-cart buttons, checkout fields, finish button)? The conversation notes "buttons move around, but it's fine for manual testing" — that is *not* fine for automation.
- Is there a **change log or PR label** we can use to know that a UI change is coming, so the automation engineer can update locators *before* the nightly run breaks?

---

## 2. Is this journey ready for reliable scheduled automation?

**No, not yet — but it is ready for on-demand automation today, and ready for scheduled automation after a small number of fixes.**

The journey itself is well-defined and deterministic at the UI level: the SauceDemo purchase flow is a textbook happy path with clear success states ("Thank you for your order!"). I can automate it in a day.

What is **not** ready is the surrounding ecosystem:

| Concern | Evidence from the brief | Impact on scheduled runs |
|---|---|---|
| Shared test accounts | "Sometimes the test users stop working… they get locked or something" | A nightly run will fail randomly when another team locks an account |
| Shared environment state | "We see weird behaviour like the cart having items already, or an order showing twice" | Pre-conditions cannot be trusted; assertions on cart count will be wrong |
| Unannounced UI churn | "The UI also changes a bit, like buttons move around" + "release note sometimes, but not always" | Locators will silently break overnight with no warning |
| No dev framework | "We do not have a framework yet" | First failures will have no scaffolding (no screenshots, no retries, no reporting) to diagnose them |

The journey is **technically automatable** today. It is **not yet operable** as a scheduled job that someone trusts to gate a release.

---

## 3. Top risks and the minimum controls before scheduled execution

### Risk 1 — Test data contention (shared accounts get locked)
- **Control:** Provision dedicated automation accounts, or wrap login in a retry that rotates through a pool. As an interim, the suite must **detect** a locked account and report it clearly rather than reporting a generic "login failed".

### Risk 2 — Environment state bleed (carts, orders from other testers)
- **Control:** Make every test **self-cleaning**. Always start from a clean session (`driver.delete_all_cookies()` + `localStorage.clear()` before navigation). Never assert "cart is empty" as a starting condition without first asserting it after a clean-up step.

### Risk 3 — Flaky locators after silent UI changes
- **Control:** Use **stable locators** (`data-test` attributes on SauceDemo — they exist and are reliable). Avoid XPath over text or position. Centralise locators in Page Objects so a UI change is a one-file fix.

### Risk 4 — No diagnostics when a scheduled run fails at 02:00
- **Control:** Minimum reporting **gate** before scheduling: screenshot on failure, browser console log captured, the failing locator and URL written to the report, and a per-test timeout so a hung browser doesn't block the suite.

### Risk 5 — Deployments mid-run
- **Control:** A pre-flight smoke test (login + add to cart) that runs first. If it fails, the rest of the suite is **skipped, not failed**, so we don't generate noisy red builds when the environment is mid-deploy.

### Minimum quality gate before turning the cron on
1. Suite is green on three consecutive on-demand runs.
2. A locator change has been simulated and the fix proven to be a one-file change.
3. Failure artefacts (screenshot, console, HAR) are produced and human-readable.
4. A named owner is on the triage rota.

---

## 4. Week-one priorities — what I would automate, and what I would deliberately not

### Automate first (week one, on-demand only)
1. **Login happy path** with `standard_user` — fastest feedback, exercises the entire stack.
2. **Login negative path** with `locked_out_user` — proves that error states are handled and that we will detect contention.
3. **Single-item purchase happy path** end-to-end (the journey in the brief) — this is the headline business flow.

These three tests give the team a working framework, a working POM, and proof that the journey is automatable. They run on developer demand and in PRs, not on a schedule.

### Deliberately *not* automate yet
- **Scheduled nightly runs.** Not until the environment and account controls above are in place. A flaky nightly job destroys trust in automation faster than no nightly job at all.
- **Cross-browser execution.** One browser (headless Chrome) is enough until the suite is stable. Cross-browser multiplies flakiness before it multiplies coverage.
- **Performance and visual regression.** Out of scope and noisy on a shared environment.
- **`problem_user` and `performance_glitch_user` flows.** Interesting, but they exist to *catch* bugs — turning them on before the happy path is stable just adds noise.
- **Data-driven matrices** (many products, many users). Premature; first prove one path works reliably.
- **Reporting dashboards / Allure / etc.** Use the built-in pytest HTML report for week one. Invest in dashboards only once the suite is stable and being run by more than one person.

The headline judgement: **build the scaffolding now, run on demand this week, schedule it only after the environment and account questions above are answered.**
