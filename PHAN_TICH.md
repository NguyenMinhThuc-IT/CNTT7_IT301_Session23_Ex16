# Phân tích và thiết kế: đọc phiếu nhập kho và bảng test báo lỗi

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về hoặc lỗi trong các bẫy |
|---|---|---|---|
| `parse_line(line)` | `line`: `str` dạng `"mã;số lượng;đơn giá"`. | Tuple `(code, qty, price)` với `code` viết hoa, `qty` và `price` là `int`. | Báo `ValueError` kèm đúng chuỗi trong `MESSAGES` theo thứ tự: số cột → mã hàng → kiểu số lượng → giá trị số lượng → kiểu đơn giá. |
| `read_receipt(lines)` | `lines`: `list[str]`. | Tuple `(items, errors)`: danh sách bộ hợp lệ và danh sách `"dòng k: <lời báo lỗi>"`. | Dòng sai không làm dừng chương trình; `lines = []` trả `([], [])`. |
| `check_error_table(cases)` | `cases`: `list[tuple[str, str]]`. | `list[int]` số thứ tự (từ `1`) các dòng không đạt. | Đạt hết trả `[]`; không báo lỗi hoặc báo sai thông báo đều bị ghi nhận là không đạt. |
| `coverage(cases)` | `cases`: `list[tuple[str, str]]`. | `dict[str, int]` ánh xạ mỗi lời báo trong `MESSAGES` → số dòng kiểm thử tương ứng. | Đủ cả 5 khóa trong `MESSAGES` (kể cả khi giá trị là `0`). |

## 2. Giải thuật `parse_line` và lưu đồ

1. Tách chuỗi theo dấu `;`: nếu `len(parts) != 3` → báo `"dòng phải có 3 cột"`.
2. Bỏ khoảng trắng thừa (`.strip()`); chuẩn hóa `code` sang chữ hoa (`.upper()`).
3. Kiểm tra `code`: phải dài 4 ký tự, bắt đầu bằng `"SP"` và 2 ký tự sau là số; sai → báo `"mã hàng không hợp lệ"`.
4. Kiểm tra `qty_text` là chuỗi số nguyên; sai → báo `"số lượng phải là số nguyên"`.
5. Chuyển `qty = int(qty_text)`: nếu `qty <= 0` → báo `"số lượng phải lớn hơn 0"`.
6. Kiểm tra `price_text` là chuỗi số nguyên; sai → báo `"đơn giá phải là số nguyên"`.
7. Trả về `(code, qty, int(price_text))`.

```text
[line] -> [split(";")] -> <len == 3?> --Sai--> ValueError(MESSAGES[0])
                                | Đúng
                          [strip / upper]
                                |
                       <mã hợp lệ SPxx?> --Sai--> ValueError(MESSAGES[1])
                                | Đúng
                    <qty_text là số nguyên?> --Sai--> ValueError(MESSAGES[2])
                                | Đúng
                          <qty > 0?> --Sai--> ValueError(MESSAGES[3])
                                | Đúng
                   <price_text là số nguyên?> --Sai--> ValueError(MESSAGES[4])
                                | Đúng
                      [Trả (code, qty, price)]
```

## 3. Thiết kế bảng `ERROR_CASES`

| Dòng phiếu | Kiểu sai | Lời báo chờ đợi | Vì sao các kiểm tra trước không báo |
|---|---|---|---|
| `"SP05;2"` | Thiếu cột | `dòng phải có 3 cột` | Kiểm tra đầu tiên. |
| `"SP05;2;10;extra"` | Thừa cột | `dòng phải có 3 cột` | Kiểm tra đầu tiên. |
| `"SP3;4;10"` | Mã sai độ dài | `mã hàng không hợp lệ` | Đã đủ 3 cột. |
| `"AB01;4;10"` | Mã sai tiền tố | `mã hàng không hợp lệ` | Đã đủ 3 cột. |
| `"SP04;ba;10"` | Số lượng là chữ | `số lượng phải là số nguyên` | Đủ 3 cột, mã `SP04` hợp lệ. |
| `"SP04;2.5;10"` | Số lượng là số thực | `số lượng phải là số nguyên` | Đủ 3 cột, mã `SP04` hợp lệ. |
| `"SP02;0;15"` | Số lượng bằng 0 | `số lượng phải lớn hơn 0` | Đủ 3 cột, mã đúng, `0` là số nguyên. |
| `"SP02;-3;15"` | Số lượng âm | `số lượng phải lớn hơn 0` | Đủ 3 cột, mã đúng, `-3` là số nguyên. |
| `"SP06;3;x"` | Đơn giá là chữ | `đơn giá phải là số nguyên` | Đủ 3 cột, mã đúng, `3` là số nguyên `> 0`. |
| `"SP06;3;10.5"` | Đơn giá là số thực | `đơn giá phải là số nguyên` | Đủ 3 cột, mã đúng, `3` là số nguyên `> 0`. |

## 4. Ba dòng của bảng viết bằng `pytest`

```python
import pytest
from dong_nhap_kho import parse_line

def test_thieu_cot():
    with pytest.raises(ValueError, match="dòng phải có 3 cột"):
        parse_line("SP05;2")

def test_so_luong_khong_duong():
    with pytest.raises(ValueError, match="số lượng phải lớn hơn 0"):
        parse_line("SP02;0;15")

def test_don_gia_sai_kieu():
    with pytest.raises(ValueError, match="đơn giá phải là số nguyên"):
        parse_line("SP06;3;x")
```

## 5. Một bản viết sai thứ tự kiểm tra và dòng bắt được nó

- **Bản viết sai:** Đưa kiểm tra `qty_text` (số lượng) lên **trước** kiểm tra `code` (mã hàng).
- **Dòng test bắt được lỗi:** `"SP3;ba;10"` (mã sai `SP3` đồng thời số lượng sai `ba`). Bản đúng sẽ báo `"mã hàng không hợp lệ"`, còn bản sai thứ tự lại báo `"số lượng phải là số nguyên"`.