# QA 데이터셋 작성 가이드

## 목적

- 검색 품질 평가에 사용할 질문-정답 데이터셋의 형식을 통일한다.
- 같은 질문셋으로 `tsvector`, dense, reranker 실험 결과를 반복 비교할 수 있게 한다.

## 저장 위치

- 경로: `data/qa/`
- 현재 파일: `data/qa/chuncheon_retrieval_qa_v1.jsonl`

## 기본 형식

- 형식: JSONL
- 한 줄에 하나의 질문 예제를 저장한다.

```json
{
  "query_id": "qa-chuncheon-v1-001",
  "question": "양육비 이행확보 지원사업에는 어떤 내용이 포함되는가?",
  "relevant_chunk_ids": ["42110106208056::제5조::main"],
  "reference_answer": "양육비 이행확보 관련 상담, 정보제공, 관계기관 연계 및 안내 등이 포함된다."
}
```

## 필드 규칙

- `query_id`
  - 데이터셋 안에서 유일해야 한다.
  - 권장 형식: `qa-chuncheon-v1-001`
- `question`
  - 실제 사용자가 할 법한 자연어 질문으로 작성한다.
- `relevant_chunk_ids`
  - 정답으로 인정할 chunk ID 목록이다.
  - 하나 이상의 chunk를 허용한다.
  - `data/processed/chunks/chuncheon_ordinance_chunks.jsonl` 또는 DB `ordinance_articles.chunks`에 실제 존재해야 한다.
- `reference_answer`
  - 정답 요약 문장이다.
  - 검색 평가에는 직접 사용하지 않지만, 사람이 검토할 때 기준 답변으로 사용한다.

## 작성 원칙

- 질문은 조례명만 묻는 질문보다 실제 정보 요구형 질문을 우선한다.
- 질문은 조문 본문을 그대로 복붙하지 않고 의미를 유지한 자연어로 바꾼다.
- 하나의 질문은 가능한 한 하나의 핵심 정보에 대응하게 작성한다.
- 정답 chunk가 여러 개인 경우 `relevant_chunk_ids`에 모두 기록한다.
- 부칙 개정 이력만 묻는 질문은 초반 QA 셋에서는 최소화한다.
- 검색 실패 분석이 필요할 때는 비슷한 표현, 축약 표현, 법률 용어 변형 질문을 추가한다.

## 초기 작성 범위

- 정책 목적
- 지원 대상
- 지원 사업
- 시장의 책무
- 정의 조항
- 시설 명칭 및 사용 대상
- 비용 감면 또는 지원 기준

## 검증 규칙

- `query_id` 중복이 없어야 한다.
- `relevant_chunk_ids`에 존재하지 않는 chunk ID가 없어야 한다.
- 동일 질문 중복을 피한다.
- 질문 수와 정답 수를 `docs/00_overview/current-status.md`에 반영한다.

## 후속 확장 방향

- 질의 유형별 분류 추가
  - 정의형
  - 대상형
  - 절차형
  - 지원형
  - 기관/책무형
- 다중 정답 chunk 허용 사례 확대
- 검색 실패 사례를 반영한 hard query 셋 분리
