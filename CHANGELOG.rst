Changelog
=========

3.0.0 (unreleased)
------------------

- Python 3.12 compatibility (Python 3.8 is no longer supported): upgrade all dependencies
  (Flask 3, Werkzeug 3, rq 3, redis 8, sentry-sdk 3, flask-mailman 1.1, gunicorn, pytest, flake8).
  [cekk]
- Replace hexagonit.recipe.cmmi (uses the ``imp`` module, removed in Python 3.12) with
  zc.recipe.cmmi to build Redis.
  [cekk]
- Remove unused raven dependency.
  [cekk]
- Remove the duplicated ``Api(routes_bp)`` call in ``create_app``: with Flask >= 2.3 it breaks
  every app creation after the first one (e.g. in the rq worker).
  [cekk]
- Remove flask-restful (unmaintained, last release in 2023): ``/add-to-queue`` is now a plain Flask
  view with the same parameters, error messages and JSON error responses. This also fixes
  form/multipart requests (rejected with "415 Unsupported Media Type" by flask-restful with
  Werkzeug >= 2.3) and returns 400 instead of 500 when the JSON body is not an object.
  [cekk]
- Fix: JobTimeoutException was caught by the retry loop of ``background_task``, so the job was never
  stopped on timeout and ``custom_failure_handler`` never called. Now it is re-raised to RQ.
  [cekk]
- ``make dev``: use ``flask --app app run --debug`` (``FLASK_ENV`` was removed in Flask 2.3).
  [cekk]
- Supervisor: retry starting the rq worker up to 20 times (about 3.5 minutes) instead of 3
  (6 seconds), so it doesn't end up in FATAL state when redis takes longer to start.
  [cekk]
- docker.cfg: start the rq worker with ``--exception-handler tasks.custom_failure_handler``
  as in production.cfg, so job timeouts are reported to Plone also in the Docker image.
  [cekk]

2.3.1 (2025-08-08)
------------------

- Code cleanup (black + isort).
  [cekk]
- Handle comunication errors in send_complete: retry 3 times until giving up.
  [cekk]

2.3.0 (2025-05-12)
------------------

- Add custom exception-handler to handle JobTimeoutException when task exceeded maximum timeout value.
  [cekk]
- Send to endpoint also an error_message.
  [cekk]
- Handle smtp timeout (default 120s) and made it configurable.
  [cekk]

2.2.2 (2025-03-21)
------------------

- Increase job_timeout to 30s to better handle retries.
  [cekk]

2.2.1 (2025-01-16)
------------------

- Improve Exceptions handling in background_task. Now it will retry the task three times if it fails.
  [cekk]
- Fix bug in send_complete method and return proper status when there is an error.
  [cekk]

2.1.0 (2024-03-14)
------------------

- Open a new smtp connection for each recipient (because new RER smtp server has a 10min timeout).
  [cekk]

2.0.1 (2023-02-15)
------------------

- Fix dependencies versions.
  [cekk]


2.0.0 (2021-11-04)
------------------

- Use flask-mailman instead of unmaintained flask-mail.
  [cekk]


1.1.0 (2021-05-21)
------------------

- Handle Exceptions and return error state.
  [cekk]
- Handle attachments.

1.0.1 (2020-09-08)
------------------

- Dynamic job_timeout based on number of recipients.
  [cekk]
- Log progress status each 1000 sent mails.
  [cekk]

1.0.0 (2020-07-27)
------------------

- Initial release.
  [cekk]
