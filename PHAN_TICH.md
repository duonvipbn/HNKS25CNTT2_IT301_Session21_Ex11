# Phân tích và thiết kế: cước theo vùng và khối lượng

## 1. Input / Output

| Hàm | Đầu vào | Trả về bình thường | Trường hợp lỗi / bẫy |
|---|---|---|---|
| `table_error` | `limits`: list số nguyên gam; `fees`: list số nguyên đồng | `None` khi có đúng `len(limits) + 1` mức và ngưỡng dương, tăng ngặt | Trả lý do sai số mức trước; nếu số mức đúng nhưng có ngưỡng không dương/trùng/không tăng thì trả `ngưỡng phải dương và tăng dần` |
| `quote` | `zone`: chuỗi tên vùng; `weight`: số nguyên gam; `tables`: dict tên vùng → cặp list `(limits, fees)` | Số nguyên cước của một kiện, sau khi chuẩn hóa tên vùng | Vùng không có trong bảng: `Vùng không hợp lệ: <tên đã chuẩn hóa>`; khối lượng không dương: `Khối lượng không hợp lệ: <weight>`; bảng sai: `Bảng cước lỗi (<vùng>): <lý do>` |
| `quote_many` | `orders`: list tuple `(mã đơn, vùng, gam)`; `tables`: dict bảng cước | List chuỗi, mỗi đơn có một dòng cước đã chuẩn hóa và dòng cuối `Tổng cước: <tổng>` | Đơn lỗi có dòng `mã | lỗi: <thông báo>` và không cộng vào tổng; list rỗng trả `["Tổng cước: 0"]` |

Thứ tự kiểm tra trong `quote`: chuẩn hóa và kiểm tra vùng, kiểm tra khối lượng dương, sau đó kiểm tra bảng cước trước khi tra mức.

## 2. Chọn `bisect_left` hay `bisect_right`

Chọn `bisect_left`: nó trả chỉ số ngưỡng đầu tiên lớn hơn hoặc bằng khối lượng. Vì “đến 500 g” bao gồm 500 g, kiện đúng ngưỡng phải lấy cước cùng chỉ số; 501 g tự chuyển sang ngưỡng kế tiếp. Cước vùng liên tỉnh có `limits = [500, 1000, 2000, 3000, 5000]`, `fees = [32000, 37000, 45000, 52000, 68000, 90000]`.

| Gam | `bisect_left` | `bisect_right` | Cước đúng |
|---:|---:|---:|---:|
| 500 | 0 | 1 | 32000 |
| 501 | 1 | 1 | 37000 |
| 3000 | 3 | 4 | 52000 |
| 3001 | 4 | 4 | 68000 |

Khi khối lượng lớn hơn ngưỡng cuối, `bisect_left` trả `len(limits)`; `fees` có thêm một mức nên chỉ số này vẫn hợp lệ.

## 3. Bảng lỗi `[500, 500, 2000]`

Với phí mẫu `[22000, 27000, 33000, 45000]`, `bisect_left` vẫn trả chỉ số hợp lệ và một con số: 500 g tìm qua chỉ số 1 rồi 0, trả chỉ số 0 nên ra 22000; 700 g thấy 500 nhỏ hơn 700, sau đó 2000 lớn hơn 700, trả chỉ số 2 nên ra 33000. Tuy nhiên ngưỡng trùng làm mất một khoảng khối lượng rõ ràng: mức phí ở chỉ số 1 không bao giờ được chọn. Các kết quả số không chứng minh bảng đúng nghiệp vụ, vì vậy phải xác thực tăng ngặt trước khi tra.

## 4. Thiết kế `quote` và lưu đồ

1. B1: Chuẩn hóa `zone` bằng `strip().lower()`.
2. B2: Nếu vùng không có trong `tables`, trả lỗi vùng.
3. B3: Nếu `weight <= 0`, trả lỗi khối lượng.
4. B4: Lấy `limits`, `fees`; kiểm tra `table_error` theo thứ tự số mức cước rồi tính dương/tăng ngặt của ngưỡng. Nếu lỗi, trả thông báo kèm vùng.
5. B5: Tính `index = bisect_left(limits, weight)` và trả `fees[index]`.

```text
[Bắt đầu]
    |
[Chuẩn hóa vùng]
    |
<Vùng có trong bảng?> -- Không --> [Trả lỗi vùng]
    | Có
<Khối lượng > 0?> ----- Không --> [Trả lỗi khối lượng]
    | Có
[Kiểm tra số mức cước]
    |
<Bảng hợp lệ?> -------- Không --> [Trả lỗi bảng]
    | Có
[index = bisect_left(limits, weight)]
    |
[Trả fees[index]]
    |
[Kết thúc]
```

## 5. Bộ dữ liệu thử

Kết quả chạy thật lấy từ `quote`, `quote_many` sau khi cài đặt; bảng lỗi dùng bản sao riêng để không thay đổi `TABLES`.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `quote("nội thành", 500, TABLES)` | `22000` (đúng ngưỡng) | `22000` |
| `quote(" ngoại thành ", 3001, TABLES)` | `65000` (ngưỡng 3000 + 1) | `65000` |
| `quote("LIÊN TỈNH", 3001, TABLES)` | `68000` | `68000` |
| `quote("hải đảo", 800, TABLES)` | `Vùng không hợp lệ: hải đảo` | `Vùng không hợp lệ: hải đảo` |
| `quote("nội thành", 0, TABLES)` | `Khối lượng không hợp lệ: 0` | `Khối lượng không hợp lệ: 0` |
| `quote("nội thành", 700, {"nội thành": ([500, 500, 2000], [1, 2, 3, 4])})` | `Bảng cước lỗi (nội thành): ngưỡng phải dương và tăng dần` | `Bảng cước lỗi (nội thành): ngưỡng phải dương và tăng dần` |
| `quote("nội thành", 700, {"nội thành": ([500, 1000], [1, 2])})` | `Bảng cước lỗi (nội thành): số mức cước phải nhiều hơn số ngưỡng một` | `Bảng cước lỗi (nội thành): số mức cước phải nhiều hơn số ngưỡng một` |
| `quote_many([], TABLES)` | `["Tổng cước: 0"]` | `["Tổng cước: 0"]` |

## 6. Độ phức tạp và kiểm tra bảng một lần

Với `m` đơn và tối đa `k` ngưỡng trong một bảng:

- Một lần `quote` tốn `O(k)` để xác minh ngưỡng và `O(log k)` để tra bằng bisect; bộ nhớ phụ `O(1)`.
- Nếu `quote_many` gọi kiểm tra đầy đủ cho từng đơn, tổng thời gian là `O(m(k + log k))`.
- Ở đây `quote_many` lưu kết quả kiểm tra theo vùng trong `validation_cache`: mỗi bảng được kiểm tra tối đa một lần, còn mỗi đơn vẫn tra bằng bisect. Với `z` vùng được sử dụng, thời gian là `O(z k + m log k)` và bộ nhớ phụ cho cache là `O(z)`. `quote` độc lập vẫn luôn kiểm tra bảng trước khi tra.
