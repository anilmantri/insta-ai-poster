# 📸 InstaAI Poster — FastAPI Microservice

An AI-powered Instagram post generator and publisher built with **FastAPI**, **Google Gemini**, and the **Instagram Graph API**. Generate scroll-stopping captions, preview posts in a mock Instagram UI, modify them manually or with AI, approve for publishing, and automate everything with a built-in cron scheduler.

---

## ✨ Features

| Feature | Description |
|---|---|
| **AI Generation** | Claude (gemini-1.5-flash) writes captions, hashtags, and image prompts from a topic |
| **Image Generation** | Optional Stability AI image generation; falls back to placeholder |
| **Preview UI** | Realistic Instagram mock preview before publishing |
| **Approval Workflow** | Pending → Modified → Approved → Posted / Rejected |
| **AI Modification** | Apply natural language instructions to refine a post |
| **Manual Modification** | Override caption or hashtags directly |
| **Instagram Publishing** | Two-step Meta Graph API flow (container → publish) |
| **Scheduler** | APScheduler cron jobs for fully automated recurring posts |
| **Auto-post Mode** | Scheduler can post without human approval |
| **REST API** | Full CRUD + workflow endpoints |
| **Dashboard UI** | Built-in web UI at `http://localhost:8000` |
| **Swagger / ReDoc** | Interactive API docs at `/docs` and `/redoc` |

---

## 🗂 Project Structure

```
insta-ai-poster/
├── app/
│   ├── main.py                  # FastAPI app + lifespan
│   ├── core/
│   │   ├── config.py            # Pydantic Settings (.env)
│   │   ├── scheduler.py         # APScheduler wrapper
│   │   └── store.py             # In-memory post store
│   ├── models/
│   │   └── post.py              # Pydantic models & PostStatus enum
│   ├── routers/
│   │   ├── posts.py             # Post generation, workflow endpoints
│   │   └── scheduler.py        # Scheduler CRUD endpoints
│   ├── services/
│   │   ├── ai_service.py        # Google Gemini integration
│   │   ├── image_service.py     # Stability AI / placeholder
│   │   └── instagram_service.py # Meta Graph API publisher
│   └── templates/
│       └── index.html           # Dashboard UI
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🔑 Prerequisites

### 1. Anthropic API Key
Sign up at [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) and create an API key.

### 2. Instagram Business Account + Meta App

You need a **Meta Developer App** connected to an **Instagram Business or Creator account**.

Steps:
1. Go to [developers.facebook.com](https://developers.facebook.com) → Create App → **Business** type
2. Add the **Instagram Graph API** product
3. Connect your Instagram Business Account under **Instagram → API setup**
4. Generate a **long-lived User Access Token** with these permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_read_engagement`
5. Get your **Instagram Business Account ID**:
   ```
   GET https://graph.facebook.com/v19.0/me/accounts?access_token=YOUR_TOKEN
   # Then: GET https://graph.facebook.com/v19.0/{page_id}?fields=instagram_business_account&access_token=YOUR_TOKEN
   ```

> ⚠️ **Image URL requirement**: Instagram's Graph API requires a **publicly accessible HTTPS image URL**. The Stability AI integration returns a `data:` URI suitable for preview only. For production, upload generated images to **AWS S3**, **Cloudinary**, or similar and return the public URL.

### 3. Stability AI API Key (Optional)
Sign up at [platform.stability.ai](https://platform.stability.ai) to enable actual image generation. Without it, a placeholder Unsplash image is used.

---

## 🚀 Local Setup

### Option A — Python virtualenv

```bash
# 1. Clone / download the project
cd insta-ai-poster

# 2. Create and activate virtualenv
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp app/.env.example .env
# Edit .env and fill in your keys (see Configuration section below)

# 5. Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open: [http://localhost:8000](http://localhost:8000)

---

### Option B — Docker Compose

```bash
# 1. Copy and fill in .env
cp app/.env.example .env

# 2. Build and start
docker-compose up --build

# Stop
docker-compose down
```

---

## ⚙️ Configuration (`.env`)

```env
# ── Anthropic (required) ──────────────────────────────────
GEMINI_API_KEY=AIza...

# ── Instagram / Meta Graph API (required for posting) ─────
INSTAGRAM_ACCESS_TOKEN=your_long_lived_access_token
INSTAGRAM_BUSINESS_ACCOUNT_ID=your_ig_business_account_id

# ── Image Generation (optional) ───────────────────────────
STABILITY_API_KEY=           # Leave blank to use placeholder

# ── Scheduler (optional) ──────────────────────────────────
SCHEDULER_ENABLED=false      # Set true to start scheduler on boot
SCHEDULER_CRON=0 9 * * *     # Cron: daily at 9 AM
SCHEDULER_TOPIC=daily inspiration
SCHEDULER_TIMEZONE=Asia/Kolkata

# ── App ───────────────────────────────────────────────────
APP_ENV=development
LOG_LEVEL=INFO
```

### Cron Expression Reference

```
┌──── minute  (0-59)
│ ┌──── hour    (0-23)
│ │ ┌──── day    (1-31)
│ │ │ ┌──── month  (1-12)
│ │ │ │ ┌──── weekday (0-6, 0=Mon)
│ │ │ │ │
0 9 * * *    → Every day at 9:00 AM
0 */6 * * *  → Every 6 hours
0 9 * * 1    → Every Monday at 9 AM
0 9,18 * * * → 9 AM and 6 PM daily
```

---

## 📡 API Reference

### Posts

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/posts/generate` | Generate AI post from topic |
| `GET` | `/api/posts/` | List all posts |
| `GET` | `/api/posts/{id}` | Get single post |
| `PATCH` | `/api/posts/{id}/modify` | Manually edit caption/hashtags |
| `POST` | `/api/posts/{id}/ai-modify?instruction=...` | AI modification |
| `POST` | `/api/posts/{id}/approve` | Approve → publish to Instagram |
| `POST` | `/api/posts/{id}/reject` | Reject a post |
| `DELETE` | `/api/posts/{id}` | Delete a post |

### Scheduler

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/scheduler/jobs` | Create a scheduled job |
| `GET` | `/api/scheduler/jobs` | List all jobs |
| `DELETE` | `/api/scheduler/jobs/{id}` | Remove a job |
| `POST` | `/api/scheduler/start` | Start scheduler |
| `POST` | `/api/scheduler/stop` | Stop scheduler |

### System

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/redoc` | ReDoc |

---

## 🔄 Post Workflow

```
Topic Input
    │
    ▼
[generate]  ──────────────────────────────► PostRecord (status: pending_preview)
    │                                               │
    │                                    ┌──────────┴──────────┐
    │                                    ▼                     ▼
    │                             [ai-modify]           [modify] (manual)
    │                                    │                     │
    │                                    └──────────┬──────────┘
    │                                               ▼
    │                                     status: modified
    │                                               │
    │                              ┌────────────────┼────────────────┐
    │                              ▼                                 ▼
    │                         [approve]                          [reject]
    │                              │                                 │
    │                              ▼                                 ▼
    │                    Background publish job               status: rejected
    │                              │
    │               ┌──────────────┴──────────────┐
    │               ▼                             ▼
    │         status: posted                status: failed
    │      (instagram_post_id set)         (rejection_reason set)
```

---

## 🧪 Example API Calls

### Generate a Post

```bash
curl -X POST http://localhost:8000/api/posts/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Morning yoga for beginners",
    "tone": "inspirational",
    "hashtag_count": 12,
    "include_emoji": true,
    "generate_image_prompt": true
  }'
```

### AI-Modify a Post

```bash
curl -X POST "http://localhost:8000/api/posts/{POST_ID}/ai-modify?instruction=Make+it+funnier+with+a+strong+CTA"
```

### Approve and Post

```bash
curl -X POST http://localhost:8000/api/posts/{POST_ID}/approve
```

### Schedule a Daily Job

```bash
curl -X POST http://localhost:8000/api/scheduler/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "daily fitness motivation",
    "cron_expr": "0 9 * * *",
    "timezone": "Asia/Kolkata",
    "tone": "inspiring",
    "hashtag_count": 10,
    "auto_post": false
  }'
```

---

## 🖥 Dashboard UI

The built-in UI is available at `http://localhost:8000` and includes:

- **Generate Post** — Topic input, tone/hashtag settings, live preview in Instagram mock, modify and approve workflow
- **All Posts** — Full post list with status badges, click to view detail
- **Scheduler** — Create/remove cron jobs, view next run times
- **API Reference** — Quick endpoint reference with links to Swagger / ReDoc

---

## 🔧 Extending the Service

### Persistent Storage
The default in-memory store resets on restart. Swap `app/core/store.py` with a SQLAlchemy/SQLite or Redis implementation.

### Public Image Hosting
In `app/services/image_service.py`, replace the Stability AI response handler to upload to S3/Cloudinary and return a public HTTPS URL instead of a `data:` URI.

### Webhook / Notification
Add a webhook call in `app/routers/posts.py` → `_publish_post()` after a successful post to notify Slack, email, etc.

### Multiple Accounts
Extend `Settings` with a list of Instagram credentials and pass the account config per request.

---

## 🛡 Security Notes

- Never commit `.env` to version control (it's in `.gitignore`)
- Long-lived Instagram tokens expire after ~60 days — implement token refresh via the Meta API
- In production, add authentication (e.g. API key header) to all endpoints
- Rate limits: Instagram Graph API allows ~200 posts per day per account

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `fastapi` | Web framework |
| `uvicorn` | ASGI server |
| `google-generativeai` | Claude AI SDK |
| `httpx` | Async HTTP client (Instagram API) |
| `apscheduler` | Cron job scheduler |
| `pydantic-settings` | `.env` config management |
| `python-multipart` | Form data support |

---

## 📄 License

MIT — free to use and modify.
