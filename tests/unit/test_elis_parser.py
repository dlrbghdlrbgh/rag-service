import unittest

from rag_service.ingestion.sources.elis.parser import ElisParser


LISTING_HTML = """
<html>
  <body>
    <div class="list-util"><p>총 499건</p></div>
    <table>
      <caption>전체자치법규 목록 테이블</caption>
      <tbody>
        <tr>
          <td>강원특별자치도 춘천시</td>
          <td>현 <a href="javascript:void(0)" onclick="fnSrchDtls('42110106208056','001'); return false;">춘천시 양육비 이행확보 지원에 관한 조례</a></td>
          <td>2026-02-26</td>
          <td>조례</td>
          <td>제정</td>
          <td>복지국 여성가족과</td>
        </tr>
      </tbody>
    </table>
  </body>
</html>
"""


DETAIL_HTML = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 양육비 이행확보 지원에 관한 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="0001006" class="txt">
            <p><strong>제1조(목적)</strong> 이 조례는 시민의 권익을 보호함을 목적으로 한다.</p>
          </div>
          <div id="0002006" class="txt">
            <p><strong>제2조(지원대상)</strong> 지원대상은 다음 각 호와 같다.</p>
            <p>1. 시민</p>
            <p>2. 단체</p>
          </div>
          <div id="BUC0001" class="txt mt50">
            <strong>부 칙</strong>
            <p>이 조례는 공포한 날부터 시행한다.</p>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""

DETAIL_HTML_WITH_INLINE_SUPPLEMENT = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 예시 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="BUC0001" class="txt mt50">
            <strong>부 칙</strong>
            이 조례는 공포한 날부터 시행한다.
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""

DETAIL_HTML_WITH_INLINE_ARTICLE = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 예시 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="BUC0005" class="txt mt50">
            제1조(시행일) 이 조례는 공포한 날부터 시행한다.
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""

DETAIL_HTML_WITH_PARAGRAPH_INLINE_HEADING = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 예시 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="BUC0005" class="txt mt50">
            <p>제1조(시행일) 이 조례는 공포한 날부터 시행한다.</p>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""

DETAIL_HTML_WITH_REPEATED_SUPPLEMENTARY_ARTICLES = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 예시 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="BUC0001" class="txt mt50">
            <p>제1조(시행일) 이 조례는 공포한 날부터 시행한다.</p>
          </div>
          <div id="BUC0002" class="txt mt50">
            <p>제1조(시행일) 이 조례는 2027년 1월 1일부터 시행한다.</p>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""

DETAIL_HTML_WITH_REPEATED_PARAGRAPH_LABELS = """
<html>
  <body>
    <div id="bdtSrch" class="post-content">
      <div class="policy-detail">
        <div class="title-area">
          <strong>춘천시 예시 조례</strong>
          <p>[시행 2026.02.26] (제정) 2026.02.26 조례 제2043호</p>
          <p>관리책임부서명 : 여성가족과 관리책임전화번호 : 033-250-3107</p>
        </div>
        <div class="cont-area no-scroll">
          <div id="0001006" class="txt">
            <p><strong>제1조(목적)</strong> 본문</p>
            <p>2. 두번째 항목</p>
            <p>2. 같은 번호가 다시 나온다.</p>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>
"""


class ElisParserTest(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = ElisParser()

    def test_parse_listing_page(self) -> None:
        page = self.parser.parse_listing_page(
            html=LISTING_HTML,
            page=1,
            page_size=100,
            detail_url_builder=lambda alr_no, hist_no: f"https://example.test?alrNo={alr_no}&histNo={hist_no}",
        )
        self.assertEqual(page.total_count, 499)
        self.assertEqual(len(page.entries), 1)
        self.assertEqual(page.entries[0].alr_no, "42110106208056")
        self.assertEqual(page.entries[0].status_marker, "현")

    def test_parse_detail_document(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=42110106208056&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.document_id, "42110106208056")
        self.assertEqual(document.ordinance_title, "춘천시 양육비 이행확보 지원에 관한 조례")
        self.assertEqual(document.metadata["effective_date"], "2026.02.26")
        self.assertEqual(len(document.articles), 3)
        self.assertEqual(document.articles[0].article_no, "제1조")
        self.assertEqual(document.articles[1].paragraphs[1].paragraph_no, "1")
        self.assertEqual(document.articles[2].article_no, "부칙")

    def test_parse_inline_supplement_without_paragraph_tag(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML_WITH_INLINE_SUPPLEMENT,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=1&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.articles[0].article_no, "부칙")
        self.assertEqual(document.articles[0].paragraphs[0].text, "이 조례는 공포한 날부터 시행한다.")

    def test_parse_inline_article_without_paragraph_tag(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML_WITH_INLINE_ARTICLE,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=1&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.articles[0].article_no, "부칙 제1조")
        self.assertEqual(document.articles[0].article_title, "시행일")
        self.assertEqual(document.articles[0].paragraphs[0].text, "이 조례는 공포한 날부터 시행한다.")

    def test_parse_paragraph_inline_heading(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML_WITH_PARAGRAPH_INLINE_HEADING,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=1&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.articles[0].article_no, "부칙 제1조")
        self.assertEqual(document.articles[0].article_title, "시행일")
        self.assertEqual(document.articles[0].paragraphs[0].text, "이 조례는 공포한 날부터 시행한다.")

    def test_parse_multiple_supplementary_blocks_with_unique_article_numbers(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML_WITH_REPEATED_SUPPLEMENTARY_ARTICLES,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=1&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.articles[0].article_no, "부칙 제1조")
        self.assertEqual(document.articles[1].article_no, "부칙2 제1조")

    def test_parse_repeated_paragraph_labels_with_unique_numbers(self) -> None:
        document = self.parser.parse_document(
            html=DETAIL_HTML_WITH_REPEATED_PARAGRAPH_LABELS,
            source_url="https://www.elis.go.kr/allalr/selectAlrBdtOne?alrNo=1&histNo=001&menuNm=allalr",
        )
        self.assertEqual(document.articles[0].paragraphs[1].paragraph_no, "2")
        self.assertEqual(document.articles[0].paragraphs[2].paragraph_no, "2#2")


if __name__ == "__main__":
    unittest.main()
