# Employee Directory (Flask + MySQL)

A simple single-file Flask web app backed by MySQL, designed for Ansible and load-balancing demos. It displays the serving hostname and database status so you can easily verify requests across multiple web servers sharing one database.

## Files

- `app.py` — Flask application
- `requirements.txt` — Python dependencies (`Flask`, `PyMySQL`, `cryptography`)
- `schema.sql` — Creates the `employees` table
- `seed.sql` — Optional sample rows (safe to run repeatedly)

## Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DB_HOST` | `127.0.0.1` | MySQL server host or IP |
| `DB_PORT` | `3306` | MySQL server port |
| `DB_NAME` | `appDB` | Target database name |
| `DB_USER` | `db_user` | MySQL username |
| `DB_PASSWORD` | *(empty)* | MySQL password |
| `PORT` | `5000` | Port Flask listens on |

## Database Setup

Load the schema (and optionally the sample rows) into your MySQL database:

```bash
mysql -u db_user -p appDB < schema.sql
mysql -u db_user -p appDB < seed.sql
```

## Running the App

Install the dependencies (either via system packages on Ubuntu/Debian—`python3-flask`, `python3-pymysql`, `python3-cryptography`—or in a virtual environment with `pip install -r requirements.txt`), set your environment variables, and run:

```bash
export DB_HOST=192.168.56.13
export DB_NAME=appDB
export DB_USER=db_user
export DB_PASSWORD=your_password
python3 app.py
```

*(Uses Flask's built-in development server for demo purposes; for production, serve `app:app` with a WSGI server such as Gunicorn.)*

## Endpoints

| Method & Path | Description |
| :--- | :--- |
| `GET /` | Web UI showing server hostname, DB status, employee list, and add form |
| `GET /employees` | JSON list of employees |
| `POST /employees` | Add an employee (supports HTML form `name` or JSON `{"name": "..."}`) |
| `GET /health` | JSON health check (`200` if DB is reachable, `503` otherwise) |
