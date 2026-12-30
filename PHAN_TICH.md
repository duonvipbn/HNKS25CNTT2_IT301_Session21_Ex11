# Phân tích và thiết kế: kỳ nghỉ k đêm rẻ nhất

## 1. Input / Output từng hàm

| Hàm | Dữ liệu đầu vào | Trả về thường | Bẫy |
|---|---|---|---|
| `window_totals(nightly, k)` | `nightly`: list số nguyên giá mỗi đêm; `k`: số đêm nguyên | List tổng các cửa sổ liên tiếp, mỗi phần tử tương ứng ngày nhận phòng tăng dần | `k <= 0`: `ValueError("số đêm phải lớn hơn 0")`; `k > len(nightly)`: `[]`; k bằng 1 trả chính `nightly`; k bằng n trả một tổng |
| `cheapest_stay(nightly, k)` | Cùng hai tham số trên | `(day, total)` của kỳ rẻ nhất; ngày sớm nhất khi bằng giá | `k <= 0` báo `ValueError`; không có cửa sổ trả `None` |
| `stays_within(nightly, k, budget)` | `nightly`, `k`, `budget` số nguyên/ngân sách | List các ngày nhận phòng tăng dần có tổng `<= budget` | `k <= 0` báo `ValueError`; `k > len(nightly)` hoặc không có ngày hợp lệ trả `[]` |
| `stay_report(nightly, k, budget)` | Cùng ba tham số | Danh sách hai dòng báo cáo | `k <= 0` ném `ValueError`; `k > len(nightly)` trả đúng một dòng bảng giá thiếu đêm |

## 2. Quy trình bốn bước Lesson 01

1. **Lời giải tính lại từ đầu:** lời giải đơn giản cộng từng nhóm k phần tử cho từng ngày.
2. **Phần việc lặp thừa:** hai cửa sổ liền nhau có chung k - 1 đêm.
3. **Bỏ phần lặp:** giữ `total` cửa sổ hiện tại, thêm đêm mới và bớt đêm cũ bằng công thức `total + nightly[i] - nightly[i-k]`.
4. **Đối chiếu:** so từng tổng của cửa sổ trượt với cách tính lại `sum(nightly[d:d+k])`, và duyệt random nhiều bộ dữ liệu nhỏ.

## 3. Giải thuật cửa sổ trượt

B1. Kiểm tra `k <= 0`, ném `ValueError`.

B2. Nếu `k > len(nightly)`, trả `[]`.

B3. Tính tổng cửa sổ đầu tiên bằng `sum(nightly[:k])`, lưu vào `totals`.

B4. Với `i` chạy từ `k` đến `len(nightly)-1`:

- Thêm đêm `nightly[i]`.
- Bớt đêm cũ `nightly[i-k]`.
- Cập nhật `total = total + nightly[i] - nightly[i-k]`.
- Thêm `total` vào `totals`.

B5. Trả `totals`.

Lưu đồ:

```text
[Bắt đầu]
    |
<k <= 0?> -- Có --> [ValueError]
    | Không
<k > len(nightly)?> -- Có --> [Trả []]
    | Không
[Tính tổng cửa sổ đầu]
    |
[Duyệt i từ k đến n-1]
    |
[Thêm đêm i, bớt đêm i-k]
    |
[Cập nhật và lưu tổng mới]
    |
[Trả totals]
```

## 4. Chạy tay k = 3

Kịch bản NIGHTLY mẫu, lấy đoạn đầu `[800, 800, 950, 1200, 1200, 800, ...]`.

| Lần trượt | Đêm thêm | Đêm bớt | Công thức | Tổng mới |
|---|---|---|---|---|
| Cửa sổ đầu | 0,1,2 |  - | `800+800+950` | 2550 |
| 1 | 1200 | 800 | `2550+1200-800` | 2950 |
| 2 | 1200 | 800 | `2950+1200-800` | 3350 |
| 3 | 800 | 950 | `3350+800-950` | 3200 |
| 4 | 750 | 1200 | `3200+750-1200` | 2750 |
| 5 | 750 | 1200 | `2750+750-1200` | 2300 |

## 5. Bảng dữ liệu thử

| Đầu vào | Mong đợi | Kết quả chạy thật |
|---|---|---|
| `NIGHTLY, k=3, budget=2500` | Dòng rẻ nhất ngày 5 tổng 2300; vừa ngân sách ngày 5,6,7 | Khớp test |
| `NIGHTLY, k=3, budget=2000` | Không ngày nào vừa ngân sách | Khớp test |
| `NIGHTLY, k=14, budget=14000` | Ngày 0, tổng 13150; vừa ngân sách ngày 0 | Khớp test |
| `NIGHTLY, k=15` | `15 đêm: bảng giá chỉ có 14 đêm` | Khớp test |
| `NIGHTLY, k=0` | `ValueError("số đêm phải lớn hơn 0")` | Khớp test |
| `[500,300,300,500,300,300], k=2` | Rẻ nhất `(1,600)` vì bằng giá nhưng chọn ngày sớm | Khớp test |
| `[]`, k=2 | `window_totals=[]`, `cheapest_stay=None`, `stays_within=[]` | Khớp test |
| `NIGHTLY, k=1` | Mỗi cửa sổ chính là giá từng đêm | Khớp test |

Các bộ ngẫu nhiên 300 lần trong test được đối chiếu với `sum(nightly[i:i+k])`.

## 6. Độ phức tạp

Cách tính lại:

- Mỗi ngày nhận phòng cộng `k` đêm.
- Có `n-k+1` cửa sổ.
- Thời gian `O(nk)`, bộ nhớ `O(n-k+1)` nếu lưu kết quả.
- Với `n=365000`, `k=90000`, số phép cộng xấp xỉ `(365000-90000+1)*90000 = 24.750.090.000` phép cộng.

Cửa sổ trượt:

- Một lần tính tổng đầu bằng tối đa `k` phép cộng.
- Mỗi lần trượt làm một phép cộng và một phép trừ.
- Có `n-k` lần trượt.
- Thời gian `O(n)`; bộ nhớ O(n-k+1) để trả list tổng.
- Với `n=365000`, `k=90000`, tổng 90000 phép cộng ban đầu cộng 275000 phép cộng và 275000 phép trừ, xấp xỉ 640000 phép cộng/trừ; ít hơn rất nhiều so với tính lại.
