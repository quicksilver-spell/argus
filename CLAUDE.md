# Argus — 경쟁 앱 인텔리전스 모니터

## 앱 목적
경쟁사 앱(Google Play / App Store)의 업데이트 내역과 Meta 광고 크리에이티브를
주 1회 자동 수집하고, 변경 감지 시 Slack 알림을 발송하는 내부 모니터링 도구.

배포 URL: https://argus.enumalabs.com

## 개발 규칙
- 코드 안에 코멘트는 최소화할 것. 로직이 자명하지 않은 경우에만 작성.
- TDD로 진행할 것. 기능 구현 전 `tests/` 안에 테스트를 먼저 작성하고, pytest로 검증 후 구현.
- 모호한 부분이 있으면 추측하지 말고 AskUserQuestion으로 확인할 것.

## 핵심 제약
- DB: SQLite at `/app/storage/data.db` — 절대 다른 경로 사용 금지
- 이미지: `/app/storage/images/{play_id}/` 하위에 저장
- 스케줄러: `AsyncIOScheduler`, 매주 월요일 09:00 KST
- `google-play-scraper`는 동기 라이브러리 → `asyncio.to_thread()` 로 반드시 감쌀 것
- Meta / Slack 환경변수 미설정 시: 예외 발생 금지, 경고 로그 후 빈 결과 반환

## 파일 역할
| 파일 | 역할 |
|------|------|
| `main.py` | FastAPI app + APScheduler lifespan 등록 |
| `database.py` | `get_db()` dependency + `create_tables()` — 스키마 변경은 여기서만 |
| `services/collector.py` | 수집 오케스트레이터 — 유일한 서비스 진입점 |
| `services/change_detector.py` | 순수 함수만, I/O 없음 |
| `scheduler.py` | 모듈 레벨 스케줄러 인스턴스 (중복 방지) |

## 환경변수
| 변수 | 필수 | 설명 |
|------|------|------|
| `SLACK_WEBHOOK_URL` | 선택 | 미설정 시 알림 없이 동작 |
| `META_ACCESS_TOKEN` | 선택 | 미설정 시 Meta 수집 skip |

## 인증 (Enumalabs Gateway 제공)
앱에서 로그인 화면 불필요. 헤더로 사용자 정보 수신:
- `X-User-Email`, `X-User-Name`, `X-User-Id`

## 명령어
```bash
# 테스트
uv run pytest tests/ -v

# 로컬 서버
uv run uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Docker
docker build -t argus .
docker run -p 8000:8000 argus
```
