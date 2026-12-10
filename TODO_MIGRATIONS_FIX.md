# TODO - Fix Django migrations OSError on Windows (Errno 22)

## Information gathered
- `python manage.py check --database default` passes.
- `python manage.py showmigrations` (and `runserver`) fails with `OSError: [Errno 22] Invalid argument` while importing migration modules.
- Migrations folders exist for most apps, but `api/migrations` appears to only contain `__init__.py`.

## Plan
1. Verify exact failing migration import using `showmigrations` (when possible) and/or by inspecting migration files.
2. Ensure migrations packages are valid Python packages (`__init__.py` present) and migration filenames are normal.
3. Identify whether project path under OneDrive/long path causes Windows filesystem import errors.
4. Move project to a short local path (e.g. `C:\SYSTEM_WMS`) and retry.

## Steps to execute
- [ ] Move project folder out of OneDrive into `C:\SYSTEM_WMS\SYSTEM_WMS`.
- [ ] Create/activate a venv there.
- [ ] Run: `python manage.py showmigrations --verbosity 2`.
- [ ] Run: `python manage.py runserver`.

