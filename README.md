# AgriTwin

> **New here?** Read `SETUP_AND_USAGE.txt` first — it's a plain-text,
> step-by-step walkthrough of installing the backend, opening the
> website, and turning on daily weather SMS. This README has the full
> reference (API docs, deployment, project structure). For training a
> real AI model on a real dataset, see `DATASETS.md`.

Or if you are new in this field and don't know any of it and installations then just install Antigravity and by uploading the AgriTwin's files tell its LLM to run the respected project it will run and you won't have the burden of understanding everything - Yours AgriTwin Team

This package contains:
- `frontend/index.html` — the complete website (landing page, register/
  login, farmer dashboard, admin console) in a single file, wired to
  the backend API below. No build step — open it in a browser.
- everything else — the Flask + MySQL backend described in this README.

## AgriTwin Backend

Complete Flask + MySQL backend for the AI Digital Twin for Smart Farming project
(HackVenture / "Vision Coder" pitch). Implements everything in the tech-stack slide:

| Layer | Technology | Where |
|---|---|---|
| Backend | Python Flask | `app.py`, `routes/` |
| AI/ML | OpenCV heuristic (TensorFlow-ready) | `services/ai_disease_detector.py` |
| Database | MySQL (via SQLAlchemy) | `models/` |
| Auth | JWT | `flask-jwt-extended` |
| Weather | OpenWeatherMap | `services/weather_service.py` |
| SMS | Twilio or MSG91, EN+HI+native language | `services/sms_service.py`, `services/translations.py` |
| Deployment | Docker / Render | `Dockerfile`, `render.yaml` |

It also implements the docx "Working" spec directly:
- Register once, upload a farm photo → AI diagnoses the crop.
- Daily automatic weather + farming-condition SMS (`services/scheduler.py`).
- Severe weather warned **2-3 days ahead** using the forecast endpoint, not just current conditions.
- Weekly reminder to re-upload a photo; if no photo, farmer gets weather-only updates + precautions.
- Additional feature: **LLM chatbot over SMS** - farmers can text a question back and get an AI answer in their language (`routes/sms_routes.py` inbound webhook, `services/llm_service.py`).

## 1. What actually runs out of the box vs. what needs your keys

| Feature | Works immediately | Needs a key |
|---|---|---|
| Register/login, JWT auth, MySQL models | ✅ | - |
| AI disease detection (OpenCV heuristic) | ✅ | - |
| Recommendation engine (disease + weather + growth stage) | ✅ | - |
| Live weather + 3-day severe forecast | needs key | `OPENWEATHER_API_KEY` (free tier) |
| Sending real SMS | needs key | `TWILIO_*` or `MSG91_*` |
| LLM translation fallback / SMS chatbot | needs key | `ANTHROPIC_API_KEY` |

Without the optional keys, the app still runs end-to-end: diagnosis happens, a
recommendation is generated, and the SMS is composed and logged to the
database with status `failed` (visible in `/api/sms/history`) instead of
actually leaving your phone. This means you can demo the entire flow locally
with zero paid services, then flip on real sending for the live demo.

The heuristic AI classifier was verified end-to-end (register → login →
upload photo → diagnosis → recommendation → SMS composed in English + Hindi
+ Marathi) during development of this backend. To use a real trained model
instead of the heuristic, drop a Keras `.h5` file at `ml_models/disease_model.h5`
- `ai_disease_detector.py` will automatically load and use it, no code changes.

## 2. Local setup

```bash
cd agritwin-backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: at minimum set DATABASE_URL to a real MySQL instance,
# or leave it pointing at MySQL and instead use sqlite for a quick local test:
#   DATABASE_URL=sqlite:///dev.db

python app.py
# -> running on http://localhost:5000
```

MySQL quick-start (if you have MySQL installed locally):
```bash
mysql -u root -p < database_schema.sql
```
(You don't strictly need to run this by hand - `db.create_all()` in `app.py`
creates all tables automatically on first run. The `.sql` file is there for
reference/manual inspection.)

### Creating an admin account
Register normally through `/api/auth/register`, then in MySQL:
```sql
UPDATE farmers SET is_admin = TRUE WHERE mobile = '9999999999';
```

## 3. API reference

All endpoints are prefixed `/api`. Protected endpoints require
`Authorization: Bearer <token>` from login/register.

### Auth
- `POST /api/auth/register` (multipart/form-data) - `name, mobile, password, state, district, crop, farm_size_acres, planting_date (YYYY-MM-DD), latitude, longitude, photo(file, optional)`
- `POST /api/auth/login` (json) - `mobile, password`

### Farmer profile
- `GET /api/farmer/me`
- `PUT /api/farmer/me` (json, partial update)
- `POST /api/farmer/me/photo` (multipart, field `photo`) - weekly re-upload

### AI Diagnosis
- `POST /api/diagnosis/upload` (multipart, field `photo`) - runs AI detection, builds recommendation, sends SMS, returns all three
- `GET /api/diagnosis/history`

### Weather
- `GET /api/weather/current` - live conditions + 3-day severe check + tips
- `GET /api/weather/history`

### SMS
- `GET /api/sms/history`
- `POST /api/sms/test` - sends yourself a sample alert (for demos)
- `POST /api/sms/inbound` - webhook for your SMS provider's "message received" callback; drives the LLM chatbot reply

### Dashboard
- `GET /api/dashboard/summary` - one call for the whole Overview tab (farmer, latest diagnosis, weather, recommendation)

### Admin (requires `is_admin=True` on the farmer)
- `GET /api/admin/farmers`
- `GET /api/admin/stats/disease-distribution`
- `GET /api/admin/stats/sms-summary`

## 4. The frontend (`frontend/index.html`)

Already wired to every endpoint above — register, login, photo upload +
AI diagnosis, live weather, SMS history, profile settings, and an admin
console. It's plain HTML/CSS/JS, no build step, no framework.

To point it at your backend, edit this line near the top of the
`<script>` tag:
```js
const API_BASE = window.AGRITWIN_API_BASE || "http://localhost:5000/api";
```
Change the fallback URL to your deployed backend (e.g. your Render URL),
or set `window.AGRITWIN_API_BASE` before this script runs if you're
embedding it elsewhere. See `SETUP_AND_USAGE.txt` for the full walkthrough
of running both pieces together locally.

## 5. Deploying (matches your "Vercel + Render" slide)

**Render (backend)**: push this folder to a GitHub repo, then in Render:
"New +" → "Blueprint" → point at the repo (uses `render.yaml`), or manually
create a "Web Service" with `env: docker`. Add a managed MySQL database
(Render, PlanetScale, or Railway all work) and paste its connection string
into `DATABASE_URL`. Set the other env vars from `.env.example` in the
Render dashboard.

**Vercel (frontend)**: deploy the existing HTML/React frontend to Vercel as
usual, and set its `API_BASE` to your Render backend URL.

## 6. Enabling the daily/weekly automated jobs

Set `RUN_SCHEDULER=1` in your environment (already set in `Dockerfile` and
`render.yaml`). This starts APScheduler jobs inside the web process:
- **07:00 IST daily**: weather + farming-condition SMS to every farmer with
  a location set (weather-only if no photo in the last 7 days).
- **Monday 08:00 IST**: reminder SMS to anyone who hasn't uploaded a photo
  in 7+ days.

For production at scale, move these to a separate worker/cron process
(e.g. Render Cron Job calling a small script) rather than running inside
the web dyno - the scaffolding is already separated in `services/scheduler.py`
so that's a small change.

## 7. Project structure

```
agritwin-backend/
├── frontend/
│   └── index.html             # complete website, wired to the API below
├── app.py                     # Flask app factory, blueprint registration
├── config.py                  # env-driven configuration
├── database_schema.sql        # reference MySQL schema
├── train_model.py             # train a real classifier on PlantVillage (see DATASETS.md)
├── DATASETS.md                # where to get training data + how to train
├── SETUP_AND_USAGE.txt        # plain-text step-by-step setup walkthrough
├── requirements.txt
├── .env.example
├── Dockerfile
├── render.yaml
├── models/
│   ├── farmer.py              # Farmer + state→language map
│   ├── diagnosis.py
│   ├── weather_log.py
│   ├── sms_log.py
│   └── chat_log.py            # SMS chatbot history
├── routes/
│   ├── auth_routes.py
│   ├── farmer_routes.py
│   ├── diagnosis_routes.py
│   ├── weather_routes.py
│   ├── sms_routes.py
│   ├── dashboard_routes.py
│   └── admin_routes.py
├── services/
│   ├── ai_disease_detector.py     # OpenCV heuristic, TF-model-ready
│   ├── weather_service.py         # OpenWeatherMap + 3-day severe scan
│   ├── recommendation_engine.py   # disease + weather + growth stage → advice
│   ├── translations.py            # EN/HI/MR/PA/TA/TE/KN/GU/BN/ML templates
│   ├── llm_service.py             # Claude-based translation + SMS chatbot
│   ├── sms_service.py             # builds multilingual body, sends, logs
│   └── scheduler.py               # daily + weekly background jobs
├── utils/
│   └── file_utils.py
└── uploads/                   # farmer photos (gitignore this in real use)
```

## 8. Honest limitations (read before your demo/judging)

- The AI model is a **tuned OpenCV colour/texture heuristic**, not a
  TensorFlow model trained on labelled leaf images. It's genuinely
  functional and gives believable results, but say so if judges ask "what
  powers this" — the architecture is ready for a real trained model
  (`ml_models/disease_model.h5`), it's just not trained here since that
  needs a labelled dataset (e.g. PlantVillage) and GPU time.
- Static SMS templates cover 8 disease classes and common weather
  conditions in 9 Indian languages. Anything outside that falls back to an
  LLM translation call, which needs `ANTHROPIC_API_KEY` and a live network
  connection at send-time.
- The scheduler runs inside the same process as the web server for
  simplicity; for real production traffic, split it into its own worker.

@AgriTwin Team - Gaurang Surte, Sarvesh Kilje, Swayam Hull, Pradip Nighot
