# Login & Sign Up – Email, Google, LinkedIn

**Project:** Jobverse. All documentation is under `docs/`.

## What’s implemented

- **Email + password**: Sign up and login (already present; password rules: 8+ chars, upper, lower, digit).
- **Login with Google**: Frontend uses Google Identity Services (GIS); backend verifies the Google ID token and creates or logs in the user.
- **Login with LinkedIn**: User is sent to LinkedIn to authorize; callback on your backend creates or logs in the user and redirects back to the frontend with tokens.

Social buttons appear on **Login** and **Sign up** only when the corresponding provider is configured.

---

## 1. Email login/signup

No extra setup. Use **Login** / **Sign up** and the existing email + password flow.

**Super admin (Jobverse):** Email `abhi@indianaispectrum.com`, password `Abhi@2906`. Create/update via `scripts/run_create_admin.bat` or `backend/data/seeds/create_admin.py`.

---

## 2. Google sign-in

### Backend

1. Create a project in [Google Cloud Console](https://console.cloud.google.com/) and enable the **Google+ API** (or **Google Identity**) and create an **OAuth 2.0 Client ID** (Web application).
2. Set **Authorized JavaScript origins** to your frontend (e.g. `http://localhost:5500` and your production URL).
3. In the project root, create or edit `backend/.env`:

```env
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
```

4. Restart the backend. The `/api/v1/auth/config` response will include `google_enabled: true` and `google_client_id`, and the frontend will show the “Sign in with Google” button.

### Frontend

The login and signup pages load the Google script and, when `google_enabled` is true, render the Google button and call your backend `POST /api/v1/auth/google` with the Google ID token. No extra frontend config if `GOOGLE_CLIENT_ID` is set in the backend `.env`.

---

## 3. LinkedIn sign-in

### Backend

1. In [LinkedIn Developer Portal](https://www.linkedin.com/developers/), create an app and get **Client ID** and **Client Secret**.
2. In the app, under **Products**, request **Sign In with LinkedIn using OpenID Connect**.
3. Under **Auth** → **OAuth 2.0 settings**, add a **Redirect URL** exactly:
   - Dev: `http://localhost:8000/api/v1/auth/linkedin/callback`
   - Prod: `https://your-api-domain.com/api/v1/auth/linkedin/callback`
4. In `backend/.env`:

```env
LINKEDIN_CLIENT_ID=your-linkedin-client-id
LINKEDIN_CLIENT_SECRET=your-linkedin-client-secret
LINKEDIN_REDIRECT_URI=http://localhost:8000/api/v1/auth/linkedin/callback
FRONTEND_URL=http://localhost:5500
```

5. Restart the backend. The frontend will show “Login with LinkedIn” when `linkedin_enabled` is true.

### Flow

- User clicks “Login with LinkedIn” → browser goes to `GET /api/v1/auth/linkedin` (backend redirects to LinkedIn).
- User authorizes → LinkedIn redirects to `LINKEDIN_REDIRECT_URI` with a `code`.
- Backend exchanges `code` for tokens, fetches profile, creates or updates the user, then redirects to `FRONTEND_URL/login.html#oauth&access_token=...&refresh_token=...`.
- The login page reads the hash, stores tokens, optionally calls `/auth/me`, then redirects to the dashboard.

---

## 4. Database (new columns)

OAuth uses two extra columns on `users`: `oauth_provider` and `oauth_id`. If the DB was created before this change:

- **SQLite**: Easiest is to delete `backend/job_hunt.db` and restart the backend so tables are recreated with the new columns.
- **PostgreSQL**: Add columns and keep data, e.g.:

```sql
ALTER TABLE users ADD COLUMN IF NOT EXISTS oauth_provider VARCHAR(50);
ALTER TABLE users ADD COLUMN IF NOT EXISTS oauth_id VARCHAR(255);
CREATE INDEX IF NOT EXISTS ix_users_oauth_id ON users(oauth_id);
```

---

## 5. API summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/auth/config` | Returns `google_enabled`, `google_client_id`, `linkedin_enabled` (and optionally `linkedin_login_url`) for the frontend. |
| POST | `/api/v1/auth/signup` | Email signup (body: `email`, `password`, `full_name`, optional `referral_code`). |
| POST | `/api/v1/auth/login` | Email login (body: `email`, `password`). |
| POST | `/api/v1/auth/google` | Google login/signup (body: `id_token` from Google). |
| GET | `/api/v1/auth/linkedin` | Redirects user to LinkedIn consent. |
| GET | `/api/v1/auth/linkedin/callback` | LinkedIn OAuth callback; redirects to frontend with tokens in URL hash. |

All auth responses that log the user in return `access_token`, `refresh_token`, and `user` (or the frontend fetches `/auth/me` after storing tokens from the LinkedIn redirect).
