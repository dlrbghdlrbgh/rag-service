# ELIS 춘천시 조례 수집 전략

## 범위

- 수집 대상: ELIS에 등록된 춘천시 현행 조례
- 수집 출처: `https://www.elis.go.kr/allalr/allAlrList`
- 검색 조건:
  - `ctpvCd=42` (`강원`)
  - `sggCd=110` (`춘천시`)
  - `ordnRuleSe=00` (`조례`)
  - `nwYn=1` (`현행`)

## 저장 규칙

- 목록 HTML: `data/raw/sources/elis/chuncheon/listings/`
- 상세 HTML: `data/raw/sources/elis/chuncheon/html/`
- manifest: `data/raw/sources/elis/chuncheon/manifest/`
- 정규화 JSONL: `data/interim/normalized/elis/chuncheon/ordinances.jsonl`
- chunk JSONL: `data/processed/chunks/chuncheon_ordinance_chunks.jsonl`

## manifest 필드

- `kind`: `listing` 또는 `detail`
- `source_url`
- `fetched_at`
- `local_path`
- `sha256`
- `metadata`
  - 목록: `page`, `page_size`, `total_count`
  - 상세: `alr_no`, `hist_no`, `title`, `status_marker`, `revision_date`

## 처리 흐름

1. 목록 검색 결과를 페이지별로 저장한다.
2. 목록에서 `alrNo`, `histNo`를 추출한다.
3. 각 조례 상세 HTML을 저장한다.
4. 저장된 HTML에서 조례명, 메타데이터, 조문 구조를 추출한다.
5. 정규화 JSONL과 chunk JSONL을 생성한다.
