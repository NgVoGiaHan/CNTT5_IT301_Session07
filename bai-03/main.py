"""Chương trình menu dòng lệnh đơn thuốc online Pharmacity. Chạy: python main.py"""
from don_thuoc import make_orders, money, add_order, cancel_order, drop_cancelled, merge_duplicates, reverse_in_place


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====")
    print("1. Xem danh sách đơn")
    print("2. Nhận đơn")
    print("3. Hủy đơn")
    print("4. Dọn danh sách")
    print("5. Thoát")


def show_orders(orders):
    """Chức năng 1: "<i>. <mã> | <trạng thái> | <tiền>" từng đơn, rồi "Tổng: <n> đơn"; rỗng in "Chưa có đơn nào."."""
    if len(orders) == 0:
        print("Chưa có đơn nào.")
        return
    for index, order in enumerate(orders, 1):
        print(str(index) + ". " + order[0] + " | " + order[1] + " | " + money(order[2]))
    print("Tổng: " + str(len(orders)) + " đơn")


def receive_order(orders):
    """Chức năng 2: nhập mã và số tiền rồi nhận đơn."""
    code = input("Mã đơn: ")
    amount_text = input("Số tiền: ")
    order = add_order(orders, code, amount_text)
    print("Đã nhận " + order[0] + ": " + money(order[2]) + ". Có " + str(len(orders)) + " đơn.")


def cancel_menu(orders):
    """Chức năng 3: nhập mã rồi hủy mọi đơn đang chờ có mã đó."""
    code = input("Mã đơn: ")
    cancelled = cancel_order(orders, code)
    print("Đã hủy " + str(cancelled) + " đơn.")


def clean_menu(orders):
    """Chức năng 4, menu phụ: 1 bỏ đơn hủy, 2 gộp đơn trùng liền nhau, 3 đảo thứ tự (mới nhất lên đầu)."""
    print("1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự")
    choice = input("Chọn thao tác: ").strip()
    if choice == "1":
        removed = drop_cancelled(orders)
        print("Đã bỏ " + str(removed) + " đơn hủy. Còn " + str(len(orders)) + " đơn.")
    elif choice == "2":
        removed = merge_duplicates(orders)
        print("Đã gộp " + str(removed) + " đơn trùng. Còn " + str(len(orders)) + " đơn.")
    elif choice == "3":
        reverse_in_place(orders)
        print("Đã đảo thứ tự danh sách.")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    orders = make_orders()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                show_orders(orders)
            elif choice == "2":
                receive_order(orders)
            elif choice == "3":
                cancel_menu(orders)
            elif choice == "4":
                clean_menu(orders)
            elif choice == "5":
                print("Đã chốt danh sách đơn. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            # Lỗi dữ liệu nhập: báo rồi quay lại menu, không dừng chương trình
            print("Lỗi: " + str(error))
        except EOFError:
            # Hết dữ liệu nhập: thoát êm
            print()
            print("Đã chốt danh sách đơn. Tạm biệt!")
            break


if __name__ == "__main__":
    main()
