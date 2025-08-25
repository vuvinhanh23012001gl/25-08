import math

# --- Hỗ trợ hình học ---
def pointInPolygon(point, polygon):
    """Thuật toán ray-casting kiểm tra điểm trong polygon"""
    x, y = point["x"], point["y"]
    inside = False
    n = len(polygon)
    for i in range(n):
        j = (i - 1) % n
        xi, yi = polygon[i]["x"], polygon[i]["y"]
        xj, yj = polygon[j]["x"], polygon[j]["y"]
        intersect = ((yi > y) != (yj > y)) and \
                    (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        if intersect:
            inside = not inside
    return inside

def rectCorners(rect):
    """Lấy danh sách 4 đỉnh của hình chữ nhật (nếu có corners thì trả luôn)"""
    if "corners" in rect and rect["corners"]:
        return rect["corners"]
    return [
        {"x": rect["x1"], "y": rect["y1"]},
        {"x": rect["x2"], "y": rect["y1"]},
        {"x": rect["x2"], "y": rect["y2"]},
        {"x": rect["x1"], "y": rect["y2"]},
    ]

def isRectInRect(inner, outer):
    """Kiểm tra rect trong rect (có xét góc xoay)"""
    outerCorners = rectCorners(outer)
    innerCorners = rectCorners(inner)
    # chỉ cần tất cả đỉnh inner nằm trong outer
    return all(pointInPolygon(c, outerCorners) for c in innerCorners)

def isCircleInCircle(inner, outer):
    """Kiểm tra circle trong circle"""
    dx = inner["cx"] - outer["cx"]
    dy = inner["cy"] - outer["cy"]
    dist = math.hypot(dx, dy)
    return dist + inner["r"] <= outer["r"]

def isRectInCircle(rect, circle):
    """Kiểm tra rect trong circle"""
    corners = rectCorners(rect)
    return all(math.hypot(p["x"]-circle["cx"], p["y"]-circle["cy"]) <= circle["r"] for p in corners)

def isCircleInRect(circle, rect):
    """Kiểm tra circle trong rect (có xét góc xoay)"""
    rectPoly = rectCorners(rect)
    testPoints = [
        {"x": circle["cx"] - circle["r"], "y": circle["cy"]},
        {"x": circle["cx"] + circle["r"], "y": circle["cy"]},
        {"x": circle["cx"], "y": circle["cy"] - circle["r"]},
        {"x": circle["cx"], "y": circle["cy"] + circle["r"]}
    ]
    return all(pointInPolygon(p, rectPoly) for p in testPoints)

# --- Kiểm tra list_min vs list_max ---
def validate_shapes(list_min, list_max):
    all_ok = True
    for i, min_shape in enumerate(list_min):
        inside_some_max = False
        for j, max_shape in enumerate(list_max):
            contained = False
            if min_shape["type"] == "rect" and max_shape["type"] == "rect":
                contained = isRectInRect(min_shape, max_shape)
            elif min_shape["type"] == "circle" and max_shape["type"] == "circle":
                contained = isCircleInCircle(min_shape, max_shape)
            elif min_shape["type"] == "rect" and max_shape["type"] == "circle":
                contained = isRectInCircle(min_shape, max_shape)
            elif min_shape["type"] == "circle" and max_shape["type"] == "rect":
                contained = isCircleInRect(min_shape, max_shape)

            if contained:
                inside_some_max = True
                print(f"✅ Min {min_shape['type']} #{i+1} nằm trong Max {max_shape['type']} #{j+1}")
                break
        if not inside_some_max:
            print(f"❌ Min {min_shape['type']} #{i+1} KHÔNG nằm trọn trong bất kỳ Max nào!")
            all_ok = False

    if not list_max:
        print("✅ OK không tìm thấy hình Max (không cần kiểm tra).")
        return True
    else:
        if all_ok:
            print("✅ OK không tìm thấy lỗi.")
            return True
        else:
            print("❌ Điểm dấu không được nằm ngoài phạm vi hình khối.")
            return False
# --- Tách list_min / list_max từ JSON ---
def extract_min_max(data):
    result = {}
    for frame_id, frame_data in data.items():
        list_min, list_max = [], []
        for shape in frame_data["shapes"]:
            if "ten_hinh_min" in shape:
                list_min.append(shape)
            if "ten_khung_max" in shape:
                list_max.append(shape)
        result[frame_id] = (list_min, list_max)
    return result

# --- Chạy kiểm tra ---
import json

with open("shapes.json","r",encoding="utf-8") as f:
    data = json.load(f)[0]   # vì JSON bạn là [ { ... } ]

frames = extract_min_max(data)

for frame_id, (list_min, list_max) in frames.items():
    print(f"\n--- Frame {frame_id} ---")
    validate_shapes(list_min, list_max)
