"""Đọc phiếu nhập kho trên KiotViet và bảng test cho các dòng phải báo lỗi."""

MESSAGES = [
    "dòng phải có 3 cột",
    "mã hàng không hợp lệ",
    "số lượng phải là số nguyên",
    "số lượng phải lớn hơn 0",
    "đơn giá phải là số nguyên",
]

ERROR_CASES = [
    # 1. Dòng phải có 3 cột
    ("SP05;2", "dòng phải có 3 cột"),
    ("SP05;2;10;extra", "dòng phải có 3 cột"),
    # 2. Mã hàng không hợp lệ (SP + 2 chữ số)
    ("SP3;4;10", "mã hàng không hợp lệ"),
    ("AB01;4;10", "mã hàng không hợp lệ"),
    # 3. Số lượng phải là số nguyên
    ("SP04;ba;10", "số lượng phải là số nguyên"),
    ("SP04;2.5;10", "số lượng phải là số nguyên"),
    # 4. Số lượng phải lớn hơn 0
    ("SP02;0;15", "số lượng phải lớn hơn 0"),
    ("SP02;-3;15", "số lượng phải lớn hơn 0"),
    # 5. Đơn giá phải là số nguyên
    ("SP06;3;x", "đơn giá phải là số nguyên"),
    ("SP06;3;10.5", "đơn giá phải là số nguyên"),
]


def _is_int_string(text):
    """Kiểm tra chuỗi có phải số nguyên (cho phép dấu '-' hoặc '+' ở đầu)."""
    if not text:
        return False
    digits = text[1:] if text[0] in ("+", "-") else text
    return digits.isdigit()


def parse_line(line):
    """Đọc dòng "mã;số lượng;đơn giá" thành (mã, số lượng, đơn giá); dòng sai thì báo ValueError với lời báo trong MESSAGES."""
    parts = line.split(";")
    if len(parts) != 3:
        raise ValueError(MESSAGES[0])

    code = parts[0].strip().upper()
    qty_text = parts[1].strip()
    price_text = parts[2].strip()

    if len(code) != 4 or not code.startswith("SP") or not code[2:].isdigit():
        raise ValueError(MESSAGES[1])

    if not _is_int_string(qty_text):
        raise ValueError(MESSAGES[2])
    qty = int(qty_text)
    if qty <= 0:
        raise ValueError(MESSAGES[3])

    if not _is_int_string(price_text):
        raise ValueError(MESSAGES[4])
    price = int(price_text)

    return code, qty, price


def read_receipt(lines):
    """Đọc cả phiếu: trả (list dòng hợp lệ đã đọc, list "dòng k: <lời báo lỗi>"); một dòng sai không làm dừng các dòng sau."""
    items = []
    errors = []
    for idx, line in enumerate(lines, start=1):
        try:
            items.append(parse_line(line))
        except ValueError as error:
            errors.append(f"dòng {idx}: {error}")
    return items, errors


def check_error_table(cases):
    """List số thứ tự (từ 1) các dòng (line, text) KHÔNG đạt: parse_line không báo ValueError, hoặc lời báo khác text."""
    failed = []
    for idx, (line, expected_text) in enumerate(cases, start=1):
        try:
            parse_line(line)
            failed.append(idx)
        except ValueError as error:
            if str(error) != expected_text:
                failed.append(idx)
    return failed


def coverage(cases):
    """Từ điển lời báo lỗi → số dòng của bảng chờ lời báo đó, đủ cả năm lời báo của MESSAGES."""
    counts = {msg: 0 for msg in MESSAGES}
    for _, expected_text in cases:
        if expected_text in counts:
            counts[expected_text] += 1
    return counts


if __name__ == "__main__":
    receipt = ["SP01;5;20", " sp07 ; 12 ; 0", "SP02;0;15", "SP3;4;10", "SP04;ba;10", "SP05;2", "SP06;3;x"]
    items, errors = read_receipt(receipt)
    print(items)
    for error in errors:
        print(error)
    print("Bảng lỗi của bạn:", len(ERROR_CASES), "dòng, không đạt:", check_error_table(ERROR_CASES))
    print(sorted(coverage(ERROR_CASES).values()))