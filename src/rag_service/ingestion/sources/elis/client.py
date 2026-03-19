from dataclasses import dataclass
from math import ceil

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://www.elis.go.kr"
LIST_PATH = "/allalr/allAlrList"
DETAIL_PATH = "/allalr/selectAlrBdtOne"


@dataclass(slots=True)
class ChuncheonElisSearch:
    ctpv_cd: str = "42"
    sgg_cd: str = "110"
    ordn_rule_se: str = "00"
    nw_yn: str = "1"
    page_size: int = 100


class ElisClient:
    def __init__(self, search: ChuncheonElisSearch | None = None) -> None:
        self.search = search or ChuncheonElisSearch()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "rag-seervice/0.1.0 (+https://www.elis.go.kr)",
            }
        )

    def fetch_search_page(self) -> str:
        response = self.session.get(f"{BASE_URL}{LIST_PATH}", timeout=30)
        response.raise_for_status()
        return response.text

    def extract_csrf_token(self, html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        field = soup.select_one('input[name="_csrf"]')
        if field is None or not field.get("value"):
            raise ValueError("Failed to extract CSRF token from ELIS search page.")
        return field["value"]

    def fetch_listing_page(self, csrf_token: str, page: int) -> str:
        response = self.session.post(
            f"{BASE_URL}{LIST_PATH}",
            data=self._build_form_payload(csrf_token=csrf_token, page=page),
            timeout=30,
        )
        response.raise_for_status()
        return response.text

    def fetch_detail_html(self, alr_no: str, hist_no: str) -> tuple[str, str]:
        params = {
            "alrNo": alr_no,
            "histNo": hist_no,
            "menuNm": "allalr",
        }
        response = self.session.get(f"{BASE_URL}{DETAIL_PATH}", params=params, timeout=30)
        response.raise_for_status()
        return response.text, response.url

    def total_pages(self, total_count: int) -> int:
        return ceil(total_count / self.search.page_size)

    def build_detail_url(self, alr_no: str, hist_no: str) -> str:
        return f"{BASE_URL}{DETAIL_PATH}?alrNo={alr_no}&histNo={hist_no}&menuNm=allalr"

    def _build_form_payload(self, csrf_token: str, page: int) -> dict[str, str]:
        return {
            "_csrf": csrf_token,
            "curPage": str(page),
            "seq": "",
            "srchTabSe": "",
            "selAlrNo": "",
            "sortSe": "",
            "sortType": "",
            "alrNo": "",
            "histNo": "",
            "artclNo": "",
            "attlistSn": "",
            "menuNm": "allalr",
            "chkTime": "",
            "sidoGbn": "",
            "ctpvCd": self.search.ctpv_cd,
            "sggCd": self.search.sgg_cd,
            "ordnRuleSe": self.search.ordn_rule_se,
            "rvsnYmdSt": "",
            "rvsnYmdEnd": "",
            "nwYn": self.search.nw_yn,
            "estrevSe": "",
            "jrsdDeptNm": "",
            "srchKwd": "",
            "pageSize": str(self.search.page_size),
        }
