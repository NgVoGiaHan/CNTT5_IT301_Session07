"""Nghiệp vụ sao kê tài khoản trên ứng dụng MB Bank.

Lịch sử giao dịch là list, cũ trước mới sau; mỗi giao dịch là [mã, nội dung, số tiền] (số tiền âm là tiền ra).
Sao kê hiển thị mới nhất trước.
"""
import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000], ["MB002", "Tiền điện", -650000], ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000], ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    """Có sẵn. -650000 -> "-650.000đ", 120000 -> "+120.000đ"."""
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    """Có sẵn. Bản cũ: list mọi giao dịch, mới nhất trước, dựng bằng insert(0, ...)."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def add_tx(txs, content, amount_text):
    """Ghi giao dịch vào cuối, mã "MB" + số thứ tự 3 chữ số (ít nhất). Lỗi (lịch sử giữ nguyên):
    "Nội dung không được để trống", "Số tiền phải là số nguyên khác 0 (âm là tiền ra)"."""
    # 1. Nội dung: bỏ khoảng trắng hai đầu, không được rỗng
    content = content.strip()
    if content == "":
        raise ValueError("Nội dung không được để trống")
    # 2. Số tiền: có thể có một dấu + hoặc - đứng đầu, phần còn lại chỉ gồm chữ số 0-9 và khác 0
    #    (loại "0", "-0", "1.5", "abc", rỗng, chỉ có dấu)
    text = amount_text.strip()
    digits = text[1:] if text[:1] in ("+", "-") else text
    if not (digits.isascii() and digits.isdigit()) or int(digits) == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
    amount = int(text)
    # Mã tự sinh: MB + số thứ tự tiếp theo, tối thiểu 3 chữ số
    tx = ["MB" + str(len(txs) + 1).zfill(3), content, amount]
    txs.append(tx)
    return tx


def latest_first(txs, k):
    """List k giao dịch gần nhất, mới nhất trước (k lớn hơn số giao dịch thì trả tất cả). Đọc theo chỉ số từ cuối, dùng append;
    không dùng insert, reverse, [::-1], reversed. Không làm đổi txs."""
    result = []
    index = len(txs) - 1        # bắt đầu từ giao dịch mới nhất (cuối list)
    # Đọc lùi từng chỉ số và nối vào cuối result: mỗi lần append là O(1) trung bình nên cả hàm O(k)
    while index >= 0 and len(result) < k:
        result.append(txs[index])
        index -= 1
    return result


def capacity_steps(n):
    """Thêm lần lượt n phần tử (số 0) vào một list rỗng; trả về list bộ (số phần tử, sys.getsizeof) tại lúc bắt đầu
    và mỗi khi getsizeof thay đổi (tức là list vừa chuyển sang vùng nhớ lớn hơn)."""
    data = []
    last_size = sys.getsizeof(data)
    steps = [(0, last_size)]          # mốc đầu tiên: list rỗng
    for _ in range(n):
        data.append(0)
        size = sys.getsizeof(data)
        # getsizeof đổi nghĩa là list vừa xin vùng nhớ mới; ghi lại mốc đó
        if size != last_size:
            steps.append((len(data), size))
            last_size = size
    return steps


def benchmark(sizes, number=3):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần statement_slow và một lần latest_first(txs, n) (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    rows = []
    for n in sizes:
        txs = make_big_txs(n)
        # timeit chạy number lần; chia cho number ra thời gian một lần, nhân 1000 để ra mili giây
        slow_ms = timeit.timeit(lambda: statement_slow(txs), number=number) / number * 1000
        fast_ms = timeit.timeit(lambda: latest_first(txs, n), number=number) / number * 1000
        rows.append((n, slow_ms, fast_ms))
    return rows
