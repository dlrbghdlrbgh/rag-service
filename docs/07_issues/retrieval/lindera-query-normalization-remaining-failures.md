# Lindera 적용 후 남은 retrieval 실패 유형

## 문제 현상

- Lindera 기반 질의 정규화 적용 후 QA v1 평균 지표는 개선됐지만, 일부 질의는 여전히 빈 결과이거나 정답이 아닌 같은 조의 다른 문단이 검색된다.

## 현재 상태

- 정규화 전:
  - `precision@5 = 0.0`
  - `recall@5 = 0.0`
  - `MRR = 0.0`
- 정규화 후:
  - `precision@5 = 0.475`
  - `recall@5 = 0.5833`
  - `MRR = 0.5278`
- 남은 빈 결과 질의: 4건
- 정답이 포함되지만 상위 1위가 아닌 질의: 1건

## 실패 유형

### 1. 같은 조 내 문단 선택 실패

- 예: `qa-chuncheon-v1-003`
- 정규화 질의: `양육비 이행확보 시장`
- 결과:
  - `제3조`는 검색되지만 정답 `②` 대신 `①`이 조회됨
- 원인:
  - 조 단위 공통 문맥은 맞지만 문단별 세부 행위가 충분히 분리되지 않음

### 2. 긴 AND 질의 과적합

- 예: `qa-chuncheon-v1-009`
- 정규화 질의: `장기등 인체조직 기증자 안식공원 관리비 면제`
- 원인:
  - 현재 PostgreSQL `simple` + `plainto_tsquery`는 모든 토큰을 AND로 묶는다.
  - 법령 문장에서는 핵심 개념 몇 개만 남기는 편이 더 유리할 수 있다.

### 3. 조항 제목과 질문 표현 차이

- 예: `qa-chuncheon-v1-007`, `qa-chuncheon-v1-010`
- 원인:
  - 질문은 `책무`, `출석`, `답변` 식으로 묻지만 조문은 복합 명사 또는 다른 표현으로 기술되는 경우가 있다.
  - 현재 정규화는 동의어/유사 표현 확장을 하지 않는다.

### 4. 조문 단위보다 별표/부칙 본문이 먼저 뜨는 문제

- 예: `qa-chuncheon-v1-008`
- 원인:
  - 특정 키워드는 본문/별표 일괄 구간에도 반복되어, 목표 조항보다 먼저 매칭될 수 있다.

## 임시 판단

- Lindera 기반 정규화는 1차 baseline 회복에는 성공했다.
- 다음 병목은 `형태소 분석 도입 여부`가 아니라 `질의 압축 규칙`과 `조/항 단위 랭킹`이다.

## 후속 조치

1. 정의형/목적형/대상형 등 질문 유형별 질의 압축 규칙 분리 검토
2. 본문/부칙/별표 chunk 타입별 가중치 또는 필터 검토
3. 같은 조 내 문단 선택을 위한 paragraph-level 랭킹 보정 검토
4. dense 검색 또는 reranker 비교 실험 전, lexical 질의 축약 전략 추가 비교

## 관련 파일 및 산출물

- `src/rag_service/retrieval/query_normalization.py`
- `src/rag_service/interfaces/cli/app.py`
- `artifacts/reports/query_normalization/`
- `artifacts/runs/query_normalization/`
