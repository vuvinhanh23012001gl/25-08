import math
import json
import os
def point_in_polygon(point, polygon):
    x, y = point
    inside = False
    n = len(polygon)
    for i in range(n):
        j = (i - 1) % n
        xi, yi = polygon[i]["x"], polygon[i]["y"]
        xj, yj = polygon[j]["x"], polygon[j]["y"]
        intersect = ((yi > y) != (yj > y)) and \
                    (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-6) + xi)
        if intersect:
            inside = not inside
    return inside

def is_rect_in_rect(inner, outer):
    # Outer có xoay
    if "corners" in outer and outer["corners"]:
        inner_corners = inner.get("corners") or [
            {"x": min(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
            {"x": min(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
            {"x": max(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
            {"x": max(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
        ]
        return all(point_in_polygon(c, outer["corners"]) for c in inner_corners)

    # Outer không xoay
    ox1, oy1 = min(outer["x1"], outer["x2"]), min(outer["y1"], outer["y2"])
    ox2, oy2 = max(outer["x1"], outer["x2"]), max(outer["y1"], outer["y2"])

    inner_corners = inner.get("corners") or [
        {"x": min(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
        {"x": min(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
        {"x": max(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
        {"x": max(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
    ]
    return all(ox1 <= p["x"] <= ox2 and oy1 <= p["y"] <= oy2 for p in inner_corners)

def is_circle_in_circle(inner, outer):
    dx = inner["cx"] - outer["cx"]
    dy = inner["cy"] - outer["cy"]
    distance = math.sqrt(dx * dx + dy * dy)
    return distance + inner["r"] <= outer["r"]

def is_rect_in_circle(rect, circle):
    corners = rect.get("corners") or [
        {"x": min(rect["x1"], rect["x2"]), "y": min(rect["y1"], rect["y2"])},
        {"x": min(rect["x1"], rect["x2"]), "y": max(rect["y1"], rect["y2"])},
        {"x": max(rect["x1"], rect["x2"]), "y": min(rect["y1"], rect["y2"])},
        {"x": max(rect["x1"], rect["x2"]), "y": max(rect["y1"], rect["y2"])},
    ]
    return all(
        math.sqrt((p["x"] - circle["cx"]) ** 2 + (p["y"] - circle["cy"]) ** 2) <= circle["r"]
        for p in corners
    )

def is_circle_in_rect(circle, rect):
    if "corners" in rect and rect["corners"]:
        test_points = [
            {"x": circle["cx"] - circle["r"], "y": circle["cy"]},
            {"x": circle["cx"] + circle["r"], "y": circle["cy"]},
            {"x": circle["cx"], "y": circle["cy"] - circle["r"]},
            {"x": circle["cx"], "y": circle["cy"] + circle["r"]},
        ]
        return all(point_in_polygon(p, rect["corners"]) for p in test_points)

    rx1, ry1 = min(rect["x1"], rect["x2"]), min(rect["y1"], rect["y2"])
    rx2, ry2 = max(rect["x1"], rect["x2"]), max(rect["y1"], rect["y2"])
    return (
        circle["cx"] - circle["r"] >= rx1 and
        circle["cx"] + circle["r"] <= rx2 and
        circle["cy"] - circle["r"] >= ry1 and
        circle["cy"] + circle["r"] <= ry2
    )


def is_shape_inside(a, b):
    if a["type"] == "rect" and b["type"] == "rect":
        return is_rect_in_rect(a, b)
    if a["type"] == "circle" and b["type"] == "circle":
        return is_circle_in_circle(a, b)
    if a["type"] == "rect" and b["type"] == "circle":
        return is_rect_in_circle(a, b)
    if a["type"] == "circle" and b["type"] == "rect":
        return is_circle_in_rect(a, b)
    return False


# ================== Hàm check tổng ==================

def check_shapes(shapes_all):
    for idx, frame in shapes_all.items():
        shapes = frame.get("shapes", [])
        if not shapes:
            print(f"Khung {idx}: ❌ Chưa có shape nào")
            continue

        list_min = [s for s in shapes if s.get("mode") == "min"]
        list_max = [s for s in shapes if s.get("mode") == "max"]

        print(f"\n====== Khung {idx} ======")
        print(f"Số shape: {len(shapes)}, MIN: {len(list_min)}, MAX: {len(list_max)}")

        if not list_max:
            print(f"❌ Không có MAX trong khung {idx}")
            continue

        all_ok = True

        # --- 1. Check min nằm trong max ---
        for i, min_shape in enumerate(list_min):
            inside_some_max = False
            for j, max_shape in enumerate(list_max):
                if is_shape_inside(min_shape, max_shape):
                    print(f"✅ Min #{i+1} nằm trong Max #{j+1}")
                    inside_some_max = True
                    break
            if not inside_some_max:
                print(f"❌ Min #{i+1} KHÔNG nằm trong bất kỳ Max nào")
                all_ok = False

        # --- 2. Check số điểm dầu ---
        for j, max_shape in enumerate(list_max):
            so_diem_dau = max_shape.get("so_diem_dau")
            if so_diem_dau is None:
                print(f"❌ Max #{j+1} thiếu field 'so_diem_dau'")
                all_ok = False
            else:
                if len(list_min) < so_diem_dau:
                    print(f"✖️ Số điểm dầu vẽ ({len(list_min)}) < số điểm dầu trong bảng ({so_diem_dau})")
                    all_ok = False
                elif len(list_min) > so_diem_dau:
                    print(f"✖️ Số điểm dầu vẽ ({len(list_min)}) > số điểm dầu trong bảng ({so_diem_dau})")
                    all_ok = False
                else:
                    print(f"✅ Số điểm dầu vẽ ({len(list_min)}) khớp với bảng ({so_diem_dau})")

        # --- 3. Check tên khung ---
        for shape in shapes:
            if "ten_khung_max" not in shape:
                print(f"❌ Thiếu 'ten_khung_max'")
                all_ok = False

        if all_ok:
            print(f"Khung {idx}: ✅ OK")
        else:
            print(f"Khung {idx}: ❌ Có lỗi")


# # ================== Demo chạy thử ==================
# if __name__ == "__main__":
#     # shapes_all = {...}  # dữ liệu Ánh đưa
#     # check_shapes(shapes_all)
#     pass

def save_shapes_to_json(shapes, filename="shapes_data.json"):
    """Lưu dữ liệu shapes vào file JSON"""
    try:
        # Nếu file chưa tồn tại thì tạo file rỗng
        if not os.path.exists(filename):
            with open(filename, "w", encoding="utf-8") as f:
                json.dump([], f)

        # Đọc dữ liệu cũ
        with open(filename, "r", encoding="utf-8") as f:
            data_old = json.load(f)

        # Thêm dữ liệu mới
        data_old.append(shapes)

        # Ghi lại file
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data_old, f, ensure_ascii=False, indent=2)

        print(f"✅ Đã lưu dữ liệu vào {filename}")
    except Exception as e:
        print(f"❌ Lỗi khi lưu JSON: {e}")