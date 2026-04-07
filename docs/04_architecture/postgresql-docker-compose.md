# PostgreSQL Docker Compose 구성

## 목적

- 개발 환경에서 동일한 PostgreSQL 실행 구성을 사용한다.
- `pgvector` extension을 초기화 시점에 활성화한다.
- 애플리케이션은 호스트에서 `RAG_POSTGRES_DSN`으로 접속한다.

## 구성 원칙

1. 이미지: `pgvector/pgvector:pg17`
2. 서비스명: `postgres`
3. 포트: `55432:5432`
4. 데이터 볼륨: `postgres_data`
5. 초기화 SQL: `docker/postgres/init/00-enable-vector.sql`

## 환경 변수

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `RAG_POSTGRES_DSN`

## 실행 순서

1. `.env.example`을 참고해 환경 변수를 준비한다.
2. `docker compose up -d`로 PostgreSQL을 실행한다.
3. `main.py db-init --schema ordinance_articles`로 스키마를 생성한다.
4. `main.py db-load-elis-chuncheon --schema ordinance_articles`로 데이터를 적재한다.
