# Deployment notes — review before use

The existing `python run.py` is a **development** entry point: it seeds demo data and enables debug mode. Do not expose it publicly. The separate `wsgi.py` uses `ProductionConfig`, does not run the seed script, and refuses to start without non-default `SECRET_KEY` and `ADMIN_SIGNUP_CODE`. Generate strong independent values and provide them privately through the deployment platform; never commit populated environment files.

The production session cookie is Secure, HttpOnly and SameSite=Lax. Terminate HTTPS at a trusted reverse proxy; plain HTTP clients will not send Secure cookies. The application does not itself set up TLS. Establish a backup and restore policy before real use.

Container commands below require a working Docker installation and have **not been verified in the current environment**:

1. Copy `.env.example` to a private file outside the source tree, fill in strong random secret and admin signup code. The file is not automatically loaded by Python; pass it via Docker or platform environment settings.
2. Build: `docker build -t quiz-lms .`
3. Persist both database and uploads: `docker volume create quiz-lms-data`
4. Run: `docker run --env-file /secure/path/quiz-lms.env -v quiz-lms-data:/data -p 8000:8000 quiz-lms`
5. Serve port 8000 only behind a configured HTTPS proxy. If a bind mount is used instead of the named volume, ensure `/data` and its upload directory are writable by container UID 10001.

Default database URL in the container is `sqlite:////data/quiz_lms.db` and upload folder is `/data/uploads`. Back up both together, preferably when writes are stopped; SQLite and the filesystem must remain consistent. The image does not include `seed.py`; production starts empty and an admin can be registered with the private code. Provision and protect the registration code appropriately.

The application uses SQLite-specific startup logic and migration, so alternate database URLs have not been validated. Gunicorn runs one worker here; this does not by itself prove correctness under concurrent requests. Competing starts and a start/edit race have SQLite regression tests and write locks, but lock contention and other concurrent workflows need further testing before scaling. Initial startup creates tables and performs an existing SQLite schema upgrade. Confirm backups and migration behavior for your own data before upgrading.

CI in `.github/workflows/core-checks.yml` ran successfully for commit `eb414e0`, including image build. Check Actions for the exact commit you intend to deploy; the successful build does not verify container execution or persistence.
