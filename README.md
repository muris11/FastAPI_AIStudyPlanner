# AI Study Planner – FastAPI v2

## Set## Integrasi dengan Laravel (cPanel)

API ini dirancang untuk diintegrasikan dengan aplikasi Laravel yang dihosting di cPanel dengan domain `aistudyplanner.getmuris.my.id`.

### Konfigurasi Environment:

#### Development (.env):

```
CORS_ORIGINS=http://127.0.0.1:8000,http://localhost:8000,https://aistudyplanner.getmuris.my.id
```

#### Production (Render):

````
CORS_ORIGINS=https://aistudyplanner.getmuris.my.id
```Lokal

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # sesuaikan jika perlu
uvicorn main:app --host 127.0.0.1 --port 8001 --reload
````

Cek: http://127.0.0.1:8001/health

## Deployment ke Render

### Opsi 1: Menggunakan Python (Direkomendasikan)

1. Push kode ke GitHub
2. Connect repository ke Render
3. Pilih **Web Service** > **Python 3**
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1`
6. Environment Variables:
   - `AI_TOKEN`: `aiplanner_110205`
   - `CORS_ORIGINS`: `https://aistudyplanner.getmuris.my.id`

### Opsi 2: Menggunakan Docker

1. Push kode ke GitHub
2. Connect repository ke Render
3. Pilih **Web Service** > **Docker**
4. Render akan otomatis mendeteksi Dockerfile
5. Environment Variables: sama seperti di atas

## Integrasi dengan Laravel (cPanel)

API ini dirancang untuk diintegrasikan dengan aplikasi Laravel yang dihosting di cPanel dengan domain `aiplanner.getmuris.my.id`.

### Konfigurasi Laravel:

Pastikan di Laravel Anda mengirim header `X-AI-TOKEN: aiplanner_110205` saat request ke API endpoints `/plan/*`.

#### Contoh implementasi di Laravel:

Lihat file `laravel-integration-example.php.txt` untuk contoh lengkap controller Laravel yang siap digunakan.

**Setup di Laravel (.env):**

```
AI_PLANNER_API_URL=https://your-render-app-url.onrender.com
```

**Routes di Laravel (web.php atau api.php):**

```php
Route::post('/api/study-planner/score', [StudyPlannerController::class, 'scoreTasks']);
Route::post('/api/study-planner/schedule', [StudyPlannerController::class, 'generateSchedule']);
Route::post('/api/study-planner/coach', [StudyPlannerController::class, 'generateCoach']);
Route::get('/api/study-planner/health', [StudyPlannerController::class, 'healthCheck']);
```

### Endpoint API yang tersedia:

- `POST /plan/score` - Scoring prioritas tugas
- `POST /plan/schedule` - Generate jadwal belajar
- `POST /plan/coach` - Generate coaching plan
- `POST /plan/replan` - Replan untuk multiple users
- `GET /health` - Health check

## Keamanan

- Set `AI_TOKEN` di environment variables, kirim header `X-AI-TOKEN: aiplanner_110205` dari Laravel.
- CORS diatur via `CORS_ORIGINS` untuk mengizinkan:
  - Development: `http://127.0.0.1:8000`, `http://localhost:8000`
  - Production: `https://aistudyplanner.getmuris.my.id`
