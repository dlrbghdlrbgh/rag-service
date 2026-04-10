# Lindera 적용 후 남은 retrieval 실패 유형

## 문제 현상

- Lindera 기반 질의 정규화만 적용했을 때보다, 문서 `chunks`도 같은 Lindera 기준 term 컬럼으로 재색인한 뒤 성능은 크게 개선됐다.
- 그 후에도 정의형 질문 1건은 정답 조항이 상위권에 오르지 못한다.

## 현재 상태

- 정규화 전:
  - `precision@5 = 0.0`
  - `recall@5 = 0.0`
  - `MRR = 0.0`
- 질의만 정규화:
  - `precision@5 = 0.475`
  - `recall@5 = 0.5833`
  - `MRR = 0.5278`
- 문서 + 질의 정규화:
  - `precision@5 = 0.6444`
  - `recall@5 = 0.9167`
  - `MRR = 0.8611`
- 남은 miss 질의: 1건

## 실패 유형

### 정의형 질문의 ranking 분산

- 예: `qa-chuncheon-v1-006`
- 정규화 질의: `사회적경제`
- 결과:
  - 정답 `제2조::main`이 상위 5위에 들지 못함
- 원인:
  - `사회적경제` 단일 개념이 제5조, 제10조, 제11조, 제17조 등 다수 조항에 반복된다.
  - 현재 lexical ranking은 정의 조항보다 반복 노출이 많은 조항을 더 높게 평가할 수 있다.

### 교차 참조가 많은 조례 간 경쟁

- 예: `qa-chuncheon-v1-009`
- 결과:
  - 정답은 포함되지만 3위
- 원인:
  - 관련 조례 자체(`춘천시 장기등ㆍ인체조직 기증 장려에 관한 조례`)가 동일 핵심어를 많이 포함해 상위에 먼저 뜬다.

## 임시 판단

- 문서와 질의를 같은 형태소 기준으로 맞추는 작업은 효과가 컸다.
- 다음 병목은 형태소 불일치가 아니라 `정의 조항 우선순위`와 `조례 간 경쟁`이다.

## 후속 조치

1. 정의형 질문에서 `정의`, `목적`, `책무` 같은 조항 제목 가중치 보정 검토
2. 조례 간 교차 참조가 많은 경우 document prior 또는 제목 가중치 보정 검토
3. dense 검색 또는 reranker 비교 실험 전, 정의형 질의 우선순위 규칙 추가 비교

## 관련 파일 및 산출물

- `src/rag_service/retrieval/query_normalization.py`
- `src/rag_service/interfaces/cli/app.py`
- `artifacts/reports/query_normalization/`
- `artifacts/runs/query_normalization/`
