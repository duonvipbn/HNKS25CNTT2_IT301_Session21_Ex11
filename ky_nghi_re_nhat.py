"""Tìm kỳ nghỉ k đêm liên tiếp rẻ nhất trong bảng giá từng đêm trên iVIVU: cửa sổ trượt kích thước cố định."""


def window_totals(nightly, k):
    """Tổng giá của mọi kỳ nghỉ k đêm liên tiếp; k > số đêm trả []; k <= 0 báo ValueError("số đêm phải lớn hơn 0")."""
    if k <= 0:
        raise ValueError("số đêm phải lớn hơn 0")
    if k > len(nightly):
        return []

    total = sum(nightly[:k])
    totals = [total]
    for i in range(k, len(nightly)):
        # Cập nhật cửa sổ: thêm đêm i, bớt đêm i-k.
        total = total + nightly[i] - nightly[i - k]
        totals.append(total)
    return totals


def cheapest_stay(nightly, k):
    """Trả (ngày nhận phòng, tổng giá) của kỳ nghỉ k đêm rẻ nhất, bằng giá thì lấy ngày sớm nhất; không có kỳ nào thì None."""
    totals = window_totals(nightly, k)
    if not totals:
        return None

    cheapest_day = 0
    cheapest_total = totals[0]
    for day in range(1, len(totals)):
        # So sánh chặt để giữ ngày sớm nhất khi các tổng bằng nhau.
        if totals[day] < cheapest_total:
            cheapest_day = day
            cheapest_total = totals[day]
    return cheapest_day, cheapest_total


def stays_within(nightly, k, budget):
    """List ngày nhận phòng (tăng dần) của các kỳ nghỉ k đêm có tổng giá không vượt budget."""
    totals = window_totals(nightly, k)
    return [day for day in range(len(totals)) if totals[day] <= budget]


def stay_report(nightly, k, budget):
    """Hai dòng báo cáo cho khách; bảng giá không đủ k đêm thì trả một dòng thông báo."""
    if k <= 0:
        raise ValueError("số đêm phải lớn hơn 0")
    if k > len(nightly):
        return [f"{k} đêm: bảng giá chỉ có {len(nightly)} đêm"]

    cheapest = cheapest_stay(nightly, k)
    cheapest_day, cheapest_total = cheapest
    lines = [f"{k} đêm rẻ nhất: nhận ngày {cheapest_day}, tổng {cheapest_total}"]

    days = stays_within(nightly, k, budget)
    if days:
        day_text = ", ".join(str(day) for day in days)
        lines.append(f"Vừa ngân sách {budget}: nhận ngày {day_text}")
    else:
        lines.append(f"Vừa ngân sách {budget}: nhận ngày không có ngày nào")
    return lines


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    nightly = [800, 800, 950, 1200, 1200, 800, 750, 750, 800, 950, 1300, 1300, 850, 700]
    for k, budget in [(3, 2500), (3, 2000), (14, 14000), (15, 9999)]:
        for line in stay_report(nightly, k, budget):
            print(line)
    try:
        stay_report(nightly, 0, 1000)
    except ValueError as error:
        print("Lỗi:", error)
