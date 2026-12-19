# User Authentication API

A beginner-friendly FastAPI project demonstrating user registration, password hashing with bcrypt, JWT Bearer authentication, Pydantic validation, SQLite persistence, and interactive Swagger documentation.

## Features

- Register users with validated name, email, and password.
- Hash passwords with bcrypt; plaintext passwords are never stored.
- Login and receive a signed JWT access token.
- Protect user endpoints with JWT Bearer authentication.
- Read public user profiles, update your own profile, and delete your own account.
- Interactive OpenAPI documentation at `/docs`.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then set a long, random `SECRET_KEY`. The app reads environment variables; for local use, you can set it in PowerShell before starting:

```powershell
$env:SECRET_KEY = "replace-with-a-long-random-secret"
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs

## API routes

| Method | Route | Authentication | Purpose |
|---|---|---|---|
| POST | `/register` | No | Create an account |
| POST | `/login` | No | Verify credentials and issue JWT |
| GET | `/users/me` | Bearer token | View your profile |
| GET | `/users` | Bearer token | List public user profiles |
| PUT | `/users/me` | Bearer token | Update your name/email |
| DELETE | `/users/me` | Bearer token | Delete your account |

## Test in Swagger

1. Call `POST /register` with a name, email, and password (at least 8 characters).
2. Call `POST /login` with the same email and password.
3. Copy the `access_token` from the response.
4. Click **Authorize** and enter the token (Swagger's Bearer scheme accepts the token).
5. Try the protected `/users/...` endpoints.

## Security notes

- Change `SECRET_KEY` to a cryptographically random secret and keep it out of Git.
- Use HTTPS in production.
- This is a learning/demo project, not a production-ready identity service. Add rate limiting, email verification, password reset, stronger account policies, migrations, and operational secret management before production.
- The default development secret is not safe for deployment.
