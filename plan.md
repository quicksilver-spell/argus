# Argus 개발 로드맵

> 경쟁 앱 인텔리전스 모니터

---

## 진행 기록

| 날짜 | 내용 |
|------|------|
| 2026-03-20 | MVP 개발 완료 — Google Play / App Store / Meta Ads 수집, 변경 감지, Slack 알림, 대시보드 |

---

## 현재 상태 (MVP ✅)

**배포 URL**: `https://argus.enumalabs.com`

### 구현 완료
- [x] 경쟁 앱 등록/관리 (CRUD)
- [x] Google Play 수집 (버전, 평점, What's New, 스크린샷)
- [x] App Store 수집 (iTunes Search API)
- [x] Meta 광고 크리에이티브 수집 (Ad Library API)
- [x] 변경 감지 (버전, What's New, 평점, 설명)
- [x] Slack 알림 (변경 시 자동 발송)
- [x] 주 1회 자동 수집 (매주 월요일 09:00 KST)
- [x] 수동 수집 트리거 (대시보드 버튼)
- [x] 웹 대시보드 (타임라인 / 스크린샷 / 광고 크리에이티브)
- [x] TDD: 42개 테스트 통과

### 필요 환경변수
```
SLACK_WEBHOOK_URL=https://hooks.slack.com/...   # 선택
META_ACCESS_TOKEN=...                            # 선택
```

---

## 2단계: 고도화

### 스크린샷 diff 시각화
- [ ] 이전 버전 스크린샷과 현재 버전 비교 UI
- [ ] 추가/삭제된 스크린샷 감지

### 앱 업데이트 알림 강화
- [ ] What's New 텍스트 변경 시 Claude AI로 요약 생성
- [ ] Slack 알림에 AI 요약 포함

### 다중 국가 지원
- [ ] App Store `country` 파라미터를 앱별로 설정 가능하게
- [ ] 국가별 평점 비교

---

## 3단계: 데이터 확장

### Google Play 광고 크리에이티브
- [ ] 앱 스토어 내 프로모션 이미지/영상 수집

### 카카오/네이버 앱 (국내 특화)
- [ ] 원스토어 지원 검토
- [ ] 네이버 앱 스토어 지원 검토

---

## 4단계: 분석 도구

- [ ] 버전별 평점 추이 차트
- [ ] 업데이트 빈도 분석 (경쟁사와 비교)
- [ ] 광고 집행 기간/빈도 분석
- [ ] `/es_api/trigger` — 외부 스케줄러에서 호출 가능한 엔드포인트

---

## 파일 구조

```
apps/argus/
├── main.py
├── database.py
├── scheduler.py
├── models/schemas.py
├── services/
│   ├── google_play.py       # ✅ Google Play scraper
│   ├── app_store.py         # ✅ iTunes Search API
│   ├── meta_ads.py          # ✅ Meta Ad Library API
│   ├── image_fetcher.py     # ✅ 이미지 다운로드
│   ├── change_detector.py   # ✅ 변경 감지 (순수 함수)
│   ├── slack_notifier.py    # ✅ Slack 알림
│   └── collector.py         # ✅ 수집 오케스트레이터
├── routers/
│   ├── apps.py              # ✅ CRUD /api/apps
│   ├── snapshots.py         # ✅ 타임라인/변경/광고
│   └── jobs.py              # ✅ 수집 트리거
├── tests/                   # ✅ 42개 테스트
└── static/index.html        # ✅ 대시보드 UI
```
