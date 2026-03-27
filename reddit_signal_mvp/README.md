# Reddit Signal MVP

공개 커뮤니티(Reddit) 글에서 **반복 문제/돈 냄새 신호**를 빠르게 찾는 로컬 MVP입니다.

## 오늘 구현 범위
- Reddit에서 게시글 20개 수집 (기본값)
- `title`, `selftext`, `score`, `num_comments`, `created_utc`, `subreddit`, `permalink` 저장
- 비용/시간/불편 키워드 기반 규칙 점수화
- `data/raw_posts.json`, `data/report.json` 생성
- 콘솔 요약 출력

## 폴더 구조

```text
reddit_signal_mvp/
  README.md
  requirements.txt
  .env.example
  main.py
  collector.py
  scorer.py
  reporter.py
  utils.py
  data/
    raw_posts.json   # 실행 시 생성
    report.json      # 실행 시 생성
```

## 사전 준비

1. Python 3.11+
2. Reddit 앱 생성 (script/personal use app)
3. API 키 준비
   - `REDDIT_CLIENT_ID`
   - `REDDIT_CLIENT_SECRET`
   - (선택) `REDDIT_USER_AGENT`

## 설치/실행 방법

```bash
cd reddit_signal_mvp
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
# .env에 Reddit 키 입력
python main.py --subreddit startups --limit 20 --sort new
```

## 실행 결과

- `data/raw_posts.json`: 원본 수집 데이터
- `data/report.json`: 신호 리포트
- 콘솔 출력 예시:

```text
collected 20 posts from r/startups
detected 3 high-priority signals
top signal: cost frustration
```

## 규칙 확장 포인트

- `scorer.py`의 `SIGNAL_RULES`에 키워드/레이블 추가
- `score_posts`에서 스코어 공식 변경
- 향후 감정분석/증가율 계산/subreddit 비교 모듈 연결 가능
