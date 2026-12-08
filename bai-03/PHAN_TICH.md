# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

Mỗi đơn là `[mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]`. Mọi lỗi dữ liệu (`ValueError`) được `main()` bắt và in `Lỗi: <thông báo>`, chương trình quay lại menu chính, không dừng.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách đơn | Không nhập | Mỗi đơn một dòng `1. PC1001 \| MOI \| 120.000đ`, cuối cùng `Tổng: 9 đơn` | Danh sách rỗng (bẫy 3): `Chưa có đơn nào.` |
| 2. Nhận đơn | Mã đơn (chuỗi, bỏ khoảng trắng hai đầu, không phân biệt hoa thường), số tiền (chuỗi) | `Đã nhận PC1007: 75.000đ. Có 10 đơn.` (đơn mới, trạng thái `MOI`, thêm vào cuối) | Mã không phải `PC` + đúng 4 chữ số (`PC12`, `AB1234`, `PC12345`, rỗng): `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`. Số tiền là `0`, âm, số thực, chữ, rỗng: `Lỗi: Số tiền phải là số nguyên dương`. Khi lỗi danh sách giữ nguyên |
| 3. Hủy đơn | Mã đơn (chuỗi, như chức năng 2) | `Đã hủy 1 đơn.` (mọi đơn mã đó đang `MOI` chuyển sang `HUY`; có k đơn trùng thì `Đã hủy k đơn.`) | Không có đơn nào mã đó, hoặc đã hủy hết (bẫy 5): `Lỗi: Không có đơn PC1002 đang chờ` |
| 4. Dọn danh sách, menu phụ | Chọn `1`, `2` hoặc `3` (chuỗi) | `1`: `Đã bỏ 3 đơn hủy. Còn 3 đơn.` `2`: `Đã gộp 3 đơn trùng. Còn 6 đơn.` `3`: `Đã đảo thứ tự danh sách.` | Chọn khác: `Lựa chọn không hợp lệ.`. Bẫy 1: bỏ đơn hủy giữ nguyên thứ tự nhận. Bẫy 2: `A, B, A` không gộp gì (`Đã gộp 0 đơn trùng.`). Bẫy 3: danh sách rỗng hay một đơn không báo lỗi, đảo một đơn giữ nguyên. Bẫy 4: 200.000 đơn bỏ 100.000 đơn hủy trong 2 giây |
| 5. Thoát | Không | `Đã chốt danh sách đơn. Tạm biệt!` | Không có bẫy |
| Menu chính | Chọn 1-5 (chuỗi) | Chạy chức năng tương ứng, rồi in lại menu | Giá trị khác (chữ, 0, rỗng...): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Các hàm trong `don_thuoc.py` không gọi `input()`, `print()`; chỉ `main.py` làm việc với bàn phím và màn hình. Các hàm dọn (`compact`, `drop_cancelled`, `merge_duplicates`, `reverse_in_place`) sửa **chính list**, không tạo list mới, và không gọi `pop`, `remove`, `insert`, `reverse()`, `[::-1]`, `reversed()`.

## 2. Luồng chương trình

```text
main():
    orders = make_orders()
    lặp mãi:
        in menu chính; đọc lựa chọn (bỏ khoảng trắng hai đầu)
        thử:
            "1": show_orders(orders)
                   rỗng: in "Chưa có đơn nào."
                   ngược lại: in từng đơn "<i>. <mã> | <trạng thái> | <tiền>" rồi "Tổng: <n> đơn"
            "2": đọc mã, đọc số tiền; add_order(orders, mã, tiền)
                   chuẩn hóa mã (bỏ khoảng trắng, chữ hoa); sai dạng -> ValueError
                   số tiền không phải số nguyên dương -> ValueError
                   thêm [mã, "MOI", tiền] vào cuối; in "Đã nhận ..."
            "3": đọc mã; k = cancel_order(orders, mã)
                   duyệt một lượt: đơn có mã đó và đang "MOI" thì đổi sang "HUY", đếm k
                   k == 0 -> ValueError("Không có đơn <MÃ> đang chờ"); in "Đã hủy k đơn."
            "4": in menu phụ; đọc thao tác
                   "1": k = drop_cancelled(orders); in "Đã bỏ k đơn hủy. Còn n đơn."
                   "2": k = merge_duplicates(orders); in "Đã gộp k đơn trùng. Còn n đơn."
                   "3": reverse_in_place(orders); in "Đã đảo thứ tự danh sách."
                   khác: in "Lựa chọn không hợp lệ."
            "5": in lời chào, thoát vòng lặp
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        bắt ValueError: in "Lỗi: " + thông báo (quay lại menu)

drop_cancelled(orders):                         # một lượt, tại chỗ
    write = 0
    cho read từ 0 tới len - 1:
        nếu orders[read] không phải "HUY": orders[write] = orders[read]; write += 1
    removed = len(orders) - write
    del orders[write:]                          # cắt đuôi đúng một lần
    trả về removed

merge_duplicates(orders):                       # giữ đơn đầu mỗi nhóm liền nhau
    rỗng -> 0
    write = 1
    cho read từ 1 tới len - 1:
        nếu mã orders[read] khác mã orders[write - 1]: orders[write] = orders[read]; write += 1
    del orders[write:]; trả về số đơn bỏ

reverse_in_place(orders):
    left = 0; right = len - 1
    khi left < right: đổi chỗ orders[left], orders[right]; left += 1; right -= 1
```

## 3. Chạy tay compact

`compact(orders)` dồn đơn `MOI` lên đầu bằng hai chỉ số: `read` duyệt từ đầu tới cuối, `write` là ô sẽ nhận đơn `MOI` tiếp theo (mọi ô trước `write` đã là đơn `MOI`). Gặp đơn `MOI` ở `read` khác `write` thì đổi chỗ hai ô (2 lần gán, đơn `HUY` bị đẩy ra sau chứ không mất), rồi `write += 1`; đơn `HUY` thì chỉ `read` đi tiếp. Ký hiệu: mã rút gọn bỏ `PC`, `M` là `MOI`, `H` là `HUY`; cột "Chỉ số ghi" là giá trị `write` **sau** bước; số lần gán cộng dồn.

Danh sách ban đầu (9 đơn mẫu): `1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M`.

| Chỉ số đọc | Chỉ số ghi | Danh sách mã sau bước | Số lần gán |
|---|---|---|---|
| 0 | 1 | `1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M` (đã đúng chỗ, không đổi chỗ) | 0 |
| 1 | 1 | `1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M` (đơn HUY, bỏ qua) | 0 |
| 2 | 2 | `1001M, 1003M, 1002H, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M` (đổi ô 1 và ô 2) | 2 |
| 3 | 3 | `1001M, 1003M, 1003M, 1002H, 1004H, 1005M, 1005M, 1005M, 1006M` (đổi ô 2 và ô 3) | 4 |
| 4 | 3 | `1001M, 1003M, 1003M, 1002H, 1004H, 1005M, 1005M, 1005M, 1006M` (đơn HUY, bỏ qua) | 4 |
| 5 | 4 | `1001M, 1003M, 1003M, 1005M, 1004H, 1002H, 1005M, 1005M, 1006M` (đổi ô 3 và ô 5) | 6 |
| 6 | 5 | `1001M, 1003M, 1003M, 1005M, 1005M, 1002H, 1004H, 1005M, 1006M` (đổi ô 4 và ô 6) | 8 |
| 7 | 6 | `1001M, 1003M, 1003M, 1005M, 1005M, 1005M, 1004H, 1002H, 1006M` (đổi ô 5 và ô 7) | 10 |
| 8 | 7 | `1001M, 1003M, 1003M, 1005M, 1005M, 1005M, 1006M, 1002H, 1004H` (đổi ô 6 và ô 8) | 12 |

Kết quả: `compact` trả `(7, 12)`: 7 đơn `MOI` nằm ở ô 0 tới 6 **đúng thứ tự nhận ban đầu**, 2 đơn `HUY` ở cuối. Mỗi đơn chỉ được đọc một lần (9 lượt đọc), tổng số lần gán không quá 2n.

## 4. remove trong vòng lặp và dồn tại chỗ

`list.remove(x)` (hoặc `del orders[i]`) xóa một phần tử rồi **dịch toàn bộ phần đứng sau** lên một ô. Gọi n là số đơn, h là số đơn hủy.

- Với 9 đơn mẫu (đơn hủy ở chỉ số 1 và 4): xóa đơn hủy đầu dịch 7 phần tử, xóa đơn hủy thứ hai (lúc này ở chỉ số 3 của list 8 đơn) dịch 4 phần tử: tổng **11** phần tử bị dịch. Dồn tại chỗ (`drop_cancelled`): mỗi đơn còn hiệu lực ghi đè đúng một ô, 7 phép gán, không dịch phần tử nào, rồi cắt hai ô đuôi một lần.
- Với 200.000 đơn, hủy xen kẽ (100.000 đơn hủy, như bẫy 4): lần xóa thứ k (k = 0, 1, ...) dịch 199.998 - 2k phần tử, tổng = **9.999.900.000** (gần 10 tỷ) phần tử bị dịch. Dồn tại chỗ chỉ ghi tối đa 100.000 lần (mỗi đơn còn lại một lần).
- Đo thật trên máy này (Python 3.12.3, hủy xen kẽ, `remove` trong vòng lặp so với `drop_cancelled`): n = 20.000 mất 660,7 ms so với 0,98 ms; n = 40.000 mất 2626,1 ms so với 1,87 ms. Gấp đôi n thì `remove` chậm khoảng 4 lần (O(n²)), dồn tại chỗ chậm khoảng 2 lần (O(n)).

| Cách | Số phần tử bị dịch | Big-O |
|---|---|---|
| remove trong vòng lặp | Mỗi lần xóa dịch toàn bộ phần sau: tổng khoảng h × n / 2; với 200.000 đơn, 100.000 hủy xen kẽ: 9.999.900.000 | O(n × h), trường hợp xấu nhất O(n²) (thêm cả tìm phần tử cần xóa của `remove`) |
| Dồn tại chỗ | 0 phần tử bị dịch: mỗi đơn đọc một lần, ghi nhiều nhất một lần (tối đa n phép gán) | O(n) thời gian, O(1) bộ nhớ phụ |

Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được:
- Phần bị cắt là **đuôi** của list, phía sau nó không còn phần tử nào nên không có gì để dịch lên.
- Chi phí của phép cắt chỉ là giải phóng k tham chiếu trong đuôi, tức O(k) với k ≤ n, và chỉ trả **một lần** cho cả danh sách. So với việc xóa từng đơn (mỗi lần O(n)), tổng chi phí của cả hàm vẫn là O(n).
- Đó cũng là lý do hàm phải dồn trước rồi mới cắt: nếu cắt từng đơn ở giữa thì mỗi lần cắt lại phải dịch phần sau.
