"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]


def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối. Lỗi: "Mã đơn phải có dạng PC và 4 chữ số", "Số tiền phải là số nguyên dương"."""
    # 1. Mã đơn: bỏ khoảng trắng hai đầu, đổi chữ hoa; phải là PC + đúng 4 chữ số 0-9
    code = code.strip().upper()
    digits = code[2:]
    if len(code) != 6 or code[:2] != "PC" or not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")
    # 2. Số tiền: chỉ gồm chữ số 0-9 (loại luôn "-5", "1.5", rỗng) và lớn hơn 0
    amount_text = amount_text.strip()
    if not (amount_text.isascii() and amount_text.isdigit()) or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    order = [code, "MOI", int(amount_text)]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy; không có đơn nào để hủy báo
    ValueError("Không có đơn <MÃ> đang chờ")."""
    code = code.strip().upper()
    cancelled = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled += 1
    if cancelled == 0:
        raise ValueError("Không có đơn " + code + " đang chờ")
    return cancelled


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng không quan trọng).
    Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    write = 0       # ô sẽ nhận đơn "MOI" tiếp theo; mọi ô trước write đều đã là đơn "MOI"
    assigns = 0
    # Một lượt duyệt: chỉ số đọc read đi từ đầu tới cuối, chỉ số ghi write luôn đi sau hoặc bằng read
    for read in range(len(orders)):
        if orders[read][1] == "MOI":
            if read != write:
                # Đổi chỗ (không mất đơn "HUY"): hai lần gán; read == write thì không cần gán
                orders[write], orders[read] = orders[read], orders[write]
                assigns += 2
            write += 1
    return write, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    write = 0
    # Dồn các đơn còn hiệu lực lên đầu bằng một lượt ghi đè; không xóa từng phần tử nên không dịch phần sau
    for read in range(len(orders)):
        if orders[read][1] != "HUY":
            orders[write] = orders[read]
            write += 1
    removed = len(orders) - write
    # Cắt phần đuôi đúng một lần (chi phí O(số đơn bỏ), không có phần tử nào đứng sau để dịch)
    del orders[write:]
    return removed


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau. Tại chỗ, một lượt.
    Trả về số đơn đã bỏ."""
    if len(orders) == 0:
        return 0
    write = 1       # ô sẽ nhận đơn giữ lại tiếp theo; đơn đầu tiên luôn được giữ
    for read in range(1, len(orders)):
        # So với đơn cuối cùng đã giữ: khác mã thì là đơn đầu của một nhóm mới (chỉ gộp đơn liền nhau)
        if orders[read][0] != orders[write - 1][0]:
            orders[write] = orders[read]
            write += 1
    removed = len(orders) - write
    del orders[write:]      # cắt đuôi một lần
    return removed


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa; không dùng reverse(), [::-1], reversed()."""
    left = 0
    right = len(orders) - 1
    # Hai chỉ số đi từ hai đầu vào giữa, đổi chỗ từng cặp; dừng khi gặp nhau (chỉ ghi, không cấp list mới)
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
