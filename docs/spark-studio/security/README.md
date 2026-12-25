# Spark Studios security check (Mon / Wed / Sat)

Joseph, 2026-12-25: "Add that security check three times per week Monday Wednesday Saturday to stay on top of any possible issues".

- Scheduled task "Spark Studios plugin security check" (trig_013Hvr7JrKDetqrjKvVNsmTu), 2:23 pm New York time, Mon/Wed/Sat,
  a fresh session each run, push notification to Joseph's phone.
- Each run is read-only on the live server: compares live studio files with this repo, reviews the connector and plugin code,
  checks the 2026-12-25 fixes are still in place (see ../directory-kit/README.md "Security review and fixes"), loads the live
  pages, counts new app registrations (counts only), writes YYYY-MM-DD.md in this folder and fast-forwards main.
- Critical or High findings: it tells Joseph in plain words and waits for his go-ahead before fixing anything.
- The task must have this repository attached (the task's settings in the Claude app), or the runs start without the code.
