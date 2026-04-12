# 데이터셋 스키마 초안

## 원천 문서

- 저장 위치: `data/raw/`
- 권장 형식: JSON

```json
{
  "document_id": "ordinance-001",
  "ordinance_title": "춘천시 예시 조례",
  "source_uri": "https://example.local/ordinance-001",
  "articles": [
    {
      "article_no": "제1조",
      "article_title": "목적",
      "paragraphs": [
        {
          "paragraph_no": "1",
          "text": "이 조례는 ..."
        }
      ]
    }
  ]
}
```

## DB 검색 단위

- 저장 위치: PostgreSQL `ordinance_articles.articles`
- 기준 식별자: `article_id`

```json
{
  "article_id": "ordinance-001::제1조",
  "document_id": "ordinance-001",
  "ordinance_title": "춘천시 예시 조례",
  "article_no": "제1조",
  "article_title": "목적",
  "content": "이 조례는 ...",
  "metadata": {
    "source_uri": "https://example.local/ordinance-001"
  }
}
```

## 질문-정답 데이터셋

- 저장 위치: `data/qa/`
- 권장 형식: JSONL
- 작성 가이드: `docs/03_data/qa-dataset-guideline.md`
- 현재 파일: `data/qa/chuncheon_retrieval_qa_v1.jsonl`

```json
{
  "query_id": "qa-chuncheon-v1-001",
  "question": "조례의 목적은 무엇인가?",
  "relevant_article_ids": ["ordinance-001::제1조"],
  "reference_answer": "조례의 목적은 ..."
}
```
