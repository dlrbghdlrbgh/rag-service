# rag-seervice

CLI 중심으로 춘천시 조례 대상 RAG 개선 실험을 수행하기 위한 저장소입니다.

## 구조

```text
rag-seervice/
├─ README.md
├─ main.py
├─ docker-compose.yml
├─ pyproject.toml
├─ docker/
│  └─ postgres/init/
├─ docs/
│  ├─ 00_overview/
│  ├─ 01_requirements/
│  ├─ 02_domain/
│  ├─ 03_data/
│  ├─ 04_architecture/
│  ├─ 05_experiments/
│  ├─ 06_evaluation/
│  └─ 07_issues/
├─ src/rag_service/
│  ├─ config/
│  ├─ domain/
│  ├─ evaluation/
│  ├─ ingestion/
│  ├─ interfaces/cli/
│  ├─ database/
│  ├─ preprocessing/
│  ├─ retrieval/
│  ├─ services/
│  └─ shared/
├─ tests/
│  ├─ integration/
│  └─ unit/
├─ scripts/
│  ├─ data/
│  ├─ dev/
│  ├─ evaluation/
│  └─ indexing/
├─ data/
│  ├─ interim/
│  ├─ processed/
│  ├─ qa/
│  └─ raw/
└─ artifacts/
   ├─ reports/
   └─ runs/
```

## 디렉터리 역할

- `docs/`: 추진 계획, 도메인 정의, 데이터셋 규칙, 아키텍처, 실험/평가 문서
- `src/rag_service/`: 재사용 가능한 애플리케이션 코드
- `tests/`: 단위 및 통합 테스트
- `scripts/`: 운영 보조 스크립트와 실험 보조 실행 파일
- `data/`: 원천/중간/정제 데이터와 QA 데이터셋
- `data/raw/sources/`: 수집한 웹 원문과 manifest
- `artifacts/`: 실험 로그와 평가 결과

## 실행 진입점

- 로컬 실행: `python main.py --help`
- 모듈 실행: `PYTHONPATH=src python -m rag_service --help`
- Docker DB 기동: `docker compose up -d`
