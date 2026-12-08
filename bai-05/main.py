"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
import sys
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def read_positive_int(text, message):
    """Đổi chuỗi thành số nguyên dương; không phải thì báo ValueError(message)."""
    text = text.strip()
    if not (text.isascii() and text.isdigit()) or int(text) < 1:
        raise ValueError(message)
    return int(text)


def show_statement(txs):
    """Chức năng 1: nhập k, in k giao dịch mới nhất trước."""
    count = read_positive_int(input("Số giao dịch: "), "Số giao dịch phải là số nguyên dương")
    for tx in latest_first(txs, count):
        print(tx[0] + " | " + tx[1] + " | " + money(tx[2]))


def record_tx(txs):
    """Chức năng 2: nhập nội dung và số tiền rồi ghi giao dịch."""
    content = input("Nội dung: ")
    amount_text = input("Số tiền (âm là tiền ra): ")
    tx = add_tx(txs, content, amount_text)
    print("Đã ghi " + tx[0] + ": " + money(tx[2]) + ".")


def show_capacity():
    """Chức năng 3: nhập n (1-100), in các mốc đổi dung lượng của list."""
    n = read_positive_int(input("Số phần tử (1-100): "), "Số phần tử phải là số nguyên từ 1 đến 100")
    if n > 100:
        raise ValueError("Số phần tử phải là số nguyên từ 1 đến 100")
    print("số phần tử | getsizeof (byte)")
    for count, size in capacity_steps(n):
        print(str(count) + " | " + str(size))


def show_benchmark():
    """Chức năng 4: đo statement_slow và latest_first với n = 20.000, 40.000, 80.000."""
    print("n | insert(0) (ms) | đọc từ cuối (ms)")
    for n, slow_ms, fast_ms in benchmark(SIZES):
        print(str(n) + " | " + format(slow_ms, ".1f") + " | " + format(fast_ms, ".2f"))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    txs = make_txs()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_statement(txs)
            elif choice == "2":
                record_tx(txs)
            elif choice == "3":
                show_capacity()
            elif choice == "4":
                show_benchmark()
            elif choice == "5":
                print("Cảm ơn quý khách đã sử dụng MB Bank!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            # Lỗi dữ liệu nhập: báo rồi quay lại menu, không dừng chương trình
            print("Lỗi: " + str(error))
        except EOFError:
            # Hết dữ liệu nhập: thoát êm
            print()
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break


if __name__ == "__main__":
    main()
