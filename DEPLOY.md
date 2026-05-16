# 배포 가이드

## 전체 구조

```
[사용자 브라우저]
      ↕ HTTPS
[Streamlit Cloud]  ←→  [Docker 백엔드 (VPS/클라우드)]
   app.py                  backend/main.py :8000
```

---

## PART 1 — 백엔드 Docker 배포

### 1-1. Docker 설치 확인

```bash
docker --version
# Docker version 24.x.x
```

없으면 → https://www.docker.com/get-started 설치

---

### 1-2. 백엔드 `.env` 파일 생성

`backend/` 폴더 안에 `.env` 생성:

```env
JWT_SECRET=여기에-긴-랜덤-문자열-최소32자
JWT_EXPIRE_MINUTES=480
```

JWT_SECRET 생성 명령:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

### 1-3. Docker 이미지 빌드

```bash
cd c:/ax-dev/ax-project/backend

docker build -t hwl-auth-backend .
```

빌드 확인:

```bash
docker images
# hwl-auth-backend   latest   abc123   ...
```

---

### 1-4. 로컬 Docker 테스트

```bash
docker run -d \
  --name hwl-backend \
  -p 8000:8000 \
  --env-file .env \
  hwl-auth-backend
```

정상 동작 확인:

```bash
# 헬스체크
curl http://localhost:8000/health
# {"status":"ok"}

# 로그인 테스트
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin"}'
# {"access_token":"eyJ...","token_type":"bearer","username":"admin","role":"admin"}
```

컨테이너 관리:

```bash
docker stop hwl-backend     # 중지
docker start hwl-backend    # 시작
docker logs hwl-backend     # 로그 확인
docker rm hwl-backend       # 삭제
```

---

### 1-5. 클라우드 서버 배포

#### 옵션 A — Railway (권장, 무료티어 있음)

1. https://railway.app 가입
2. New Project → Deploy from GitHub
3. `backend/` 폴더를 GitHub 레포에 포함 후 연결
4. Variables 탭에서 환경변수 추가:
   ```
   JWT_SECRET=your-secret
   JWT_EXPIRE_MINUTES=480
   ```
5. 배포 후 URL 확인: `https://hwl-backend-xxx.railway.app`

#### 옵션 B — Render (무료티어 있음)

1. https://render.com 가입
2. New → Web Service → Connect GitHub
3. Root Directory: `backend`
4. Environment: Docker
5. Environment Variables에 JWT_SECRET 등 추가
6. Deploy → URL: `https://hwl-backend.onrender.com`

#### 옵션 C — 직접 VPS (Ubuntu)

```bash
# 서버 접속
ssh user@your-server-ip

# Docker 설치
curl -fsSL https://get.docker.com | sh

# 코드 받기
git clone https://github.com/yourname/ax-project.git
cd ax-project/backend

# .env 생성
echo "JWT_SECRET=$(openssl rand -hex 32)" > .env
echo "JWT_EXPIRE_MINUTES=480" >> .env

# 빌드 & 실행
docker build -t hwl-auth .
docker run -d \
  --name hwl-backend \
  -p 8000:8000 \
  --env-file .env \
  --restart=always \
  hwl-auth

# 방화벽 오픈
ufw allow 8000
```

> HTTPS가 필요하면 Nginx + Certbot으로 리버스 프록시 구성 (선택).

---

## PART 2 — 프론트엔드 Streamlit Cloud 배포

### 2-1. GitHub 레포 준비

레포 루트 파일 구조:

```
ax-project/
├── app.py
├── requirements.txt
├── styles/
│   └── default.md
├── exporters/
│   ├── __init__.py
│   └── pptx.py
└── backend/
    ├── main.py
    ├── auth.py
    ├── users.py
    └── Dockerfile
```

`.gitignore` 생성 (루트에):

```
.env
.venv/
__pycache__/
*.pyc
contents/exports/
```

GitHub에 올리기:

```bash
cd c:/ax-dev/ax-project
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/yourname/ax-project.git
git push -u origin main
```

---

### 2-2. Streamlit Cloud 배포

1. https://share.streamlit.io 접속 → GitHub 계정 로그인
2. **New app** 클릭
3. 설정:
   ```
   Repository : yourname/ax-project
   Branch     : main
   Main file  : app.py
   ```
4. **Advanced settings** → **Secrets** 탭에 추가:

```toml
OPENAI_API_KEY = "sk-..."
TAVILY_API_KEY = "tvly-..."
BACKEND_URL    = "https://hwl-backend-xxx.railway.app"
```

> `BACKEND_URL`이 localhost가 아니면 내장 백엔드 자동 시작 안 함.
> 외부 Docker 백엔드로 직접 통신.

5. **Deploy** 클릭 → 2~3분 후 URL 발급:
   `https://yourname-ax-project-app-xxxx.streamlit.app`

---

## PART 3 — 로컬 개발 (Docker 없이)

프로젝트 루트 `.env`:

```env
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...
BACKEND_URL=http://localhost:8000
JWT_SECRET=dev-secret-key
JWT_EXPIRE_MINUTES=480
```

실행:

```bash
cd c:/ax-dev/ax-project
.venv/Scripts/activate
streamlit run app.py
```

`BACKEND_URL=localhost` 감지 → FastAPI 백그라운드 스레드 자동 기동
→ 브라우저 `http://localhost:8501` → 로그인 페이지 표시

샘플 계정:

| 아이디 | 비밀번호 | 권한 |
|--------|----------|------|
| admin | admin | admin |
| teacher | teacher123 | editor |

---

## 환경별 요약

| 환경 | 프론트엔드 | 백엔드 | BACKEND_URL |
|------|-----------|--------|-------------|
| 로컬 개발 | `streamlit run app.py` | 자동 내장 스레드 | `http://localhost:8000` |
| 스테이징 | 로컬 Streamlit | `docker run` | `http://localhost:8000` |
| 프로덕션 | Streamlit Cloud | Railway / Render / VPS | `https://your-backend.com` |

---

## 트러블슈팅

### CORS 오류
`backend/main.py`에 `allow_origins=["*"]` 설정됨. 문제 없음.

### Streamlit Cloud에서 백엔드 연결 안 됨
Secrets의 `BACKEND_URL`이 `https://`인지 확인.
Railway · Render는 기본 HTTPS 제공.

### Docker 재시작 후 토큰 무효화
`JWT_SECRET`을 `.env`로 고정하면 해결.
컨테이너 재시작해도 Secret 동일하면 기존 토큰 유효.

### 포트 충돌 (로컬)
```bash
# Windows — 8000 포트 사용 프로세스 확인
netstat -ano | findstr :8000
```
충돌 시 `BACKEND_URL=http://localhost:8001` 로 변경 후
Docker `-p 8001:8000` 으로 실행.

### Streamlit Cloud 배포 후 흰 화면
Secrets에 `BACKEND_URL` 누락 여부 확인.
Logs 탭에서 에러 메시지 확인.
