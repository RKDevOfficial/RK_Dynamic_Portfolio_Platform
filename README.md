# RK Dynamic Portfolio Platform v2.0

A database-driven Django portfolio with a custom HTML/CSS/JavaScript management workspace. The default Django Admin URL is intentionally not exposed.

## Features
- Public profile, projects, skills, education, experience, credentials, contact form and downloadable PDF CV.
- Custom staff sign-in, password change, logout and responsive glass-style dashboard.
- Profile and CV editing, project/skill/education/experience/certificate CRUD, contact message read/unread/delete.
- Project drafts, published state, search within management tables, persistent theme and collapsible navigation.
- Daily aggregated public page-view counts and seven-day chart. These count page loads, not unique people; staff views are excluded. Counts start after the upgrade. No tracking identifiers are stored.

## Fresh Windows installation
Extract the package into a project directory, then run `powershell -ExecutionPolicy Bypass -File .\setup.ps1`. This installs dependencies, generates migrations, migrates, runs tests and creates fictional sample records. Create a staff account with `.\.venv\Scripts\python.exe manage.py createsuperuser`. Start with `.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8021`.

## Upgrade from v1.0
Stop the development server first. Back up the entire project (including data and migrations) if it contains important content. Extract v2 over the existing directory with overwrite; do not delete `data`, `.venv` or existing migration files. Run `powershell -ExecutionPolicy Bypass -File .\upgrade.ps1`. The script copies the existing SQLite database to a timestamped backup before migrating, then checks and tests. It does not seed demo records. Existing credentials, content and media are retained if the migration succeeds. Start the server as before.

Public site: http://127.0.0.1:8021/

Management: http://127.0.0.1:8021/dashboard/

Sign in using your existing staff/superuser account. No default admin route is provided. The original Django admin app is retained internally for compatibility, but no management functions depend on its UI. Custom management is staff-only, not a multi-tenant platform. Only give staff access to trusted editors; all staff can edit all portfolio records.

## Testing
`python manage.py test portfolio` includes original portfolio tests and custom dashboard tests. Python syntax, JavaScript syntax and ZIP integrity were checked in the package environment; Django runtime tests could not be run there because Django is unavailable. Run the tests locally before publishing.

## Deployment
Local development only. Configure production secrets, allowed hosts, HTTPS, secure cookies, static/media hosting, rate limiting, backups and database settings before public deployment. Uploaded files are not automatically removed from disk when records are deleted. No email delivery, real-time notifications or unique-visitor tracking. Replace fictional demo content before publication.
