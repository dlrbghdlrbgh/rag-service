# 춘천시 조례 정규화 중복 ID 이슈

## 문제 현상

- 정규화 결과에서 동일 `article_id`, `paragraph_id`, `chunk_id`가 반복 생성되었다.
- PostgreSQL 적재 시 `ON CONFLICT`로 일부 레코드가 덮어써져 로더 처리 건수와 실제 저장 건수가 달라졌다.

## 발생 조건

- ELIS 상세 HTML에서 `BUC...` 블록으로 표시되는 부칙이 여러 번 존재하는 문서
- 같은 문서 안에 `부칙 제1조(시행일)` 같은 조문이 여러 번 존재하는 문서
- 한 조문 안에 같은 문단 번호 표기(`2.`, `②`, `main`)가 반복되는 문서

## 원인 분석

1. 부칙 블록의 `제1조`를 본칙 `제1조`와 동일하게 파싱했다.
2. 여러 부칙 블록의 `부칙 제1조`를 서로 구분하지 않았다.
3. 같은 조문 안에서 반복되는 문단 번호를 그대로 `paragraph_no`로 사용했다.

## 조치 내용

- 부칙 블록은 `부칙`, `부칙2`, `부칙3`처럼 블록 순번을 반영하도록 변경했다.
- 부칙 안의 조문은 `부칙 제1조`, `부칙2 제1조`처럼 구분되도록 변경했다.
- 문단 번호가 반복되면 `#2`, `#3` suffix를 붙여 유일성을 보장하도록 변경했다.

## 결과

- 정규화 데이터 기준 `duplicate_article_ids = 0`
- 정규화 데이터 기준 `duplicate_paragraph_ids = 0`
- chunk 산출물 기준 `duplicate_chunk_ids = 0`

## 관련 파일

- `src/rag_service/ingestion/sources/elis/parser.py`
- `src/rag_service/database/loader.py`
- `tests/unit/test_elis_parser.py`
