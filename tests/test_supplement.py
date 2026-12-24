"""supplement_scraper.py 解析的迴歸測試（執行方式同 test_scraper.py）。"""
from supplement_scraper import extract_detail_ids, parse_detail

PAIRS = [("回收分級", "第二級"), ("文號", "FDA藥字第1號"),
         ("發布日期", "2026/12/08"), ("發文日期", "2026/11/19"),
         ("產品", "測試錠 TEST"), ("許可證字號", "衛署藥製字第000001號"),
         ("批號", "A1，共1批藥品。"), ("許可證持有者", "測試公司"),
         ("原因", "測試原因"), ("備註", "測試備註")]


def page(per_row, pairs=PAIRS):
    cells = [f'<td style="x">{k}</td>\n<td>{v}</td>' for k, v in pairs]
    rows = ["".join(cells[i:i + per_row]) for i in range(0, len(cells), per_row)]
    return "<table>" + "".join(f"<tr>{r}</tr>" for r in rows) + "</table>"


def test_two_pairs_per_row_layout():
    """2026-12-24 官網改版：一列兩組欄位，只讀第一組會漏掉文號等欄位"""
    record = parse_detail(page(2))
    assert record["文號"] == "FDA藥字第1號"
    assert record["日期"] == "2026/12/08"   # 發布日期，不是發文日期
    assert record["許可證持有者"] == "測試公司"
    assert record["原因"] == "測試原因"


def test_one_pair_per_row_layout_gives_same_record():
    assert parse_detail(page(1)) == parse_detail(page(2))


def test_missing_core_field_returns_none():
    assert parse_detail(page(2, [p for p in PAIRS if p[0] != "產品"])) is None


def test_extract_detail_ids():
    html = ('<a href="productContent.aspx?id=1842">B</a>'
            '<a href="productContent.aspx?id=1843">A</a>'
            '<a href="productContent.aspx?id=1843">A</a>')
    assert extract_detail_ids(html) == [1843, 1842]
    assert extract_detail_ids("<a href='Product.aspx'>x</a>") == []
