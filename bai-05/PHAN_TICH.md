# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

Mỗi giao dịch là `[mã, nội dung, số tiền]`, số tiền âm là tiền ra; lịch sử xếp cũ trước, mới sau. Mọi lỗi dữ liệu (`ValueError`) được `main()` bắt và in `Lỗi: <thông báo>`, chương trình quay lại menu chính, không dừng.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sao kê gần nhất | `k`: số giao dịch (chuỗi, số nguyên dương) | k giao dịch mới nhất trước, mỗi dòng `MB005 \| Tiền nhà \| -4.500.000đ` | Bẫy 1: k lớn hơn số giao dịch thì in tất cả; lịch sử rỗng thì không in dòng nào. k sai (rỗng, chữ, 0, âm, số thực): `Lỗi: Số giao dịch phải là số nguyên dương` |
| 2. Ghi giao dịch | Nội dung (chuỗi, bỏ khoảng trắng hai đầu), số tiền (chuỗi, số nguyên khác 0, có thể có dấu `+` hoặc `-`) | `Đã ghi MB006: -45.000đ.` (mã tự sinh `MB` + số thứ tự, ít nhất 3 chữ số; giao dịch thêm vào cuối) | Nội dung rỗng: `Lỗi: Nội dung không được để trống`. Số tiền `0`, `-0`, `1.5`, chữ, rỗng, chỉ có dấu `-`: `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)`. Khi lỗi lịch sử giữ nguyên |
| 3. Quan sát dung lượng list | `n`: số phần tử (chuỗi, số nguyên từ 1 đến 100) | Dòng `số phần tử \| getsizeof (byte)` rồi mỗi mốc đổi dung lượng một dòng `17 \| 248` (kể cả mốc `0 \| 56` của list rỗng) | n không phải số nguyên từ 1 đến 100 (0, 101, chữ, rỗng): `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100`. Bẫy 3: các mốc lấy từ `sys.getsizeof` thật trên máy chạy, không chép từ đề |
| 4. Đo bản cũ và bản mới | Không nhập | Dòng `n \| insert(0) (ms) \| đọc từ cuối (ms)` rồi 3 dòng cho n = 20000, 40000, 80000 | Bẫy 4: bản mới sao kê 300.000 giao dịch trong 1 giây (đọc từ cuối bằng `append`) |
| 5. Thoát | Không | `Cảm ơn quý khách đã sử dụng MB Bank!` | Không có bẫy |
| Menu chính | Chọn 1-5 (chuỗi) | Chạy chức năng tương ứng, rồi in lại menu | Giá trị khác (chữ, 0, rỗng...): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Các hàm trong `sao_ke.py` không gọi `input()`, `print()`; chỉ `main.py` làm việc với bàn phím và màn hình. `latest_first` không gọi `insert`, `reverse`, `[::-1]`, `reversed` và không làm đổi lịch sử.

## 2. Luồng chương trình

```text
main():
    txs = make_txs()
    lặp mãi:
        in menu chính; đọc lựa chọn (bỏ khoảng trắng hai đầu)
        thử:
            "1": đọc k; k không phải số nguyên dương -> ValueError
                 in từng giao dịch của latest_first(txs, k) dạng "<mã> | <nội dung> | <tiền>"
            "2": đọc nội dung, đọc số tiền; tx = add_tx(txs, nội dung, tiền)
                   nội dung rỗng -> ValueError; số tiền sai -> ValueError
                   thêm [mã tự sinh, nội dung, tiền] vào cuối; in "Đã ghi <mã>: <tiền>."
            "3": đọc n; n ngoài 1..100 -> ValueError
                 in tiêu đề rồi từng mốc (số phần tử, getsizeof) của capacity_steps(n)
            "4": in tiêu đề; với n = 20000, 40000, 80000: benchmark đo statement_slow và latest_first(txs, n)
            "5": in lời chào, thoát vòng lặp
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        bắt ValueError: in "Lỗi: " + thông báo (quay lại menu)

latest_first(txs, k):                         # không đổi txs
    result = []; index = len(txs) - 1
    khi index >= 0 và len(result) < k:
        result.append(txs[index]); index -= 1
    trả về result

capacity_steps(n):
    data = []; mốc đầu = (0, getsizeof(data))
    n lần: data.append(0); nếu getsizeof(data) khác lần trước thì ghi mốc (len(data), getsizeof)
```

## 3. insert(0) và đọc từ cuối

`statement_slow` dựng sao kê bằng `result.insert(0, tx)` cho từng giao dịch. Khi `result` đang có i phần tử, `insert(0, ...)` phải dịch **i** tham chiếu sang phải để lấy chỗ ở ô 0. Dựng n giao dịch dịch tổng cộng 0 + 1 + 2 + ... + (n - 1) = **n(n - 1) / 2** tham chiếu:

| n | Số tham chiếu bị dịch của bản cũ |
|---|---|
| 20.000 | 199.990.000 |
| 40.000 | 799.980.000 |
| 80.000 | 3.199.960.000 |

Big-O: bản cũ (`insert(0)`) là **O(n²)**; bản mới (đọc theo chỉ số từ cuối rồi `append`) là **O(n)**: mỗi giao dịch được đọc một lần và nối vào cuối một lần, không dịch phần tử nào (mỗi `append` O(1) trung bình, xem mục 4).

Phiên bản Python, máy đo: Python 3.12.3, Linux; số liệu là trung bình một lần gọi (`timeit`, `number = 3`), mỗi lần chạy lại lệch chút ít:

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---|---|---|
| 20.000 | 29,3 | 0,90 |
| 40.000 | 121,2 | 2,19 |
| 80.000 | 494,2 | 3,76 |

Khi n gấp đôi: `insert(0)` tăng khoảng **4 lần** (29,3 → 121,2 → 494,2, mỗi bước gấp khoảng 4,1), đúng với O(n²); đọc từ cuối tăng khoảng **2 lần** (0,90 → 2,19 → 3,76; số đo nhỏ nên dao động nhiều, nhưng cùng bậc với O(n)). Ở n = 80.000 bản mới nhanh hơn khoảng 130 lần.

## 4. Mốc dung lượng list (n = 40)

Số đo bằng `capacity_steps(40)` trên máy này (Python 3.12.3). Mỗi tham chiếu chiếm 8 byte, nên `(getsizeof - 56) / 8` là số ô đã cấp:

| Số phần tử | getsizeof (byte) | Tăng thêm | Số ô đã cấp |
|---|---|---|---|
| 0 | 56 | | 0 |
| 1 | 88 | +32 | 4 |
| 5 | 120 | +32 | 8 |
| 9 | 184 | +64 | 16 |
| 17 | 248 | +64 | 24 |
| 25 | 312 | +64 | 32 |
| 33 | 376 | +64 | 40 |

Các mốc đổi ở số phần tử 1, 5, 9, 17, 25, 33: đúng lúc thêm phần tử vượt quá số ô đã cấp (4, 8, 16, 24, 32), list xin vùng nhớ lớn hơn. Giữa hai mốc `getsizeof` không đổi dù list đang dài thêm. Mốc đầu `0 | 56` là list rỗng (chưa cấp ô nào). Con số có thể khác ở bản Python khác, nên bài đo trên chính máy chạy.

Vì sao `append` tính trung bình vẫn nhanh dù thỉnh thoảng phải chép sang vùng nhớ mới: mỗi lần hết chỗ, list cấp lại vùng lớn hơn **theo tỉ lệ** (khoảng 1/8 số phần tử hiện có cộng một ít, như thấy ở bảng: số ô đã cấp tăng 4, 8, 16, 24, 32, 40), chứ không chỉ thêm một ô. Cấp theo tỉ lệ nghĩa là dung lượng tăng dần theo cấp số nhân (hệ số khoảng 1,125), nên số lần phải chép chỉ là O(log n), và tổng số phần tử phải chép qua mọi lần cấp lại chỉ vào khoảng 9n, tức tỉ lệ với n. Chia đều cho n lần `append` thì mỗi lần tốn **O(1) trung bình** (chi phí khấu hao); phần lớn các lần `append` chỉ ghi vào một ô còn trống. Ngược lại `insert(0)` phải dịch cả list trong **mọi** lần gọi, không có chuyện "thỉnh thoảng".
