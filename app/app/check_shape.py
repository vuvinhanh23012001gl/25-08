import math
import json
import os

def point_in_polygon(point, polygon):
    x, y = point["x"], point["y"]
    inside = False
    n = len(polygon)
    for i in range(n):
        j = (i - 1) % n
        xi, yi = polygon[i]["x"], polygon[i]["y"]
        xj, yj = polygon[j]["x"], polygon[j]["y"]

        intersect = ((yi > y) != (yj > y)) and \
                    (x < (xj - xi) * (y - yi) / ((yj - yi) if (yj - yi) != 0 else 1e-6) + xi)
        if intersect:
            inside = not inside
    return inside

# --- Rect trong Rect ---
def is_rect_in_rect(inner, outer):
    # Nếu outer có xoay
    if "corners" in outer and outer["corners"]:
        inner_corners = inner.get("corners", [
            {"x": min(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
            {"x": min(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
            {"x": max(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
            {"x": max(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])}
        ])
        return all(point_in_polygon(c, outer["corners"]) for c in inner_corners)

    # Nếu outer không xoay
    ox1, oy1 = min(outer["x1"], outer["x2"]), min(outer["y1"], outer["y2"])
    ox2, oy2 = max(outer["x1"], outer["x2"]), max(outer["y1"], outer["y2"])
    inner_corners = inner.get("corners", [
        {"x": min(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
        {"x": min(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])},
        {"x": max(inner["x1"], inner["x2"]), "y": min(inner["y1"], inner["y2"])},
        {"x": max(inner["x1"], inner["x2"]), "y": max(inner["y1"], inner["y2"])}
    ])
    return all(ox1 <= p["x"] <= ox2 and oy1 <= p["y"] <= oy2 for p in inner_corners)

# --- Circle trong Circle ---
def is_circle_in_circle(inner, outer):
    dx = inner["cx"] - outer["cx"]
    dy = inner["cy"] - outer["cy"]
    dist = math.hypot(dx, dy)
    return dist + inner["r"] <= outer["r"]

# --- Rect trong Circle ---
def is_rect_in_circle(rect, circle):
    corners = rect.get("corners", [
        {"x": min(rect["x1"], rect["x2"]), "y": min(rect["y1"], rect["y2"])},
        {"x": min(rect["x1"], rect["x2"]), "y": max(rect["y1"], rect["y2"])},
        {"x": max(rect["x1"], rect["x2"]), "y": min(rect["y1"], rect["y2"])},
        {"x": max(rect["x1"], rect["x2"]), "y": max(rect["y1"], rect["y2"])}
    ])
    return all(math.hypot(p["x"] - circle["cx"], p["y"] - circle["cy"]) <= circle["r"] for p in corners)

# --- Circle trong Rect ---
def is_circle_in_rect(circle, rect):
    if "corners" in rect and rect["corners"]:
        test_points = [
            {"x": circle["cx"] - circle["r"], "y": circle["cy"]},
            {"x": circle["cx"] + circle["r"], "y": circle["cy"]},
            {"x": circle["cx"], "y": circle["cy"] - circle["r"]},
            {"x": circle["cx"], "y": circle["cy"] + circle["r"]}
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

# --- Hàm kiểm tra toàn bộ list_min nằm trong list_max ---
def validate_shapes(list_min, list_max):
    all_ok = True

    for i, min_shape in enumerate(list_min):
        inside_some_max = False

        for j, max_shape in enumerate(list_max):
            contained = False
            if min_shape["type"] == "rect" and max_shape["type"] == "rect":
                contained = is_rect_in_rect(min_shape, max_shape)
            elif min_shape["type"] == "circle" and max_shape["type"] == "circle":
                contained = is_circle_in_circle(min_shape, max_shape)
            elif min_shape["type"] == "rect" and max_shape["type"] == "circle":
                contained = is_rect_in_circle(min_shape, max_shape)
            elif min_shape["type"] == "circle" and max_shape["type"] == "rect":
                contained = is_circle_in_rect(min_shape, max_shape)

            if contained:
                inside_some_max = True
                print(f"✅ Min {min_shape['type']} #{i+1} nằm trọn trong Max {max_shape['type']} #{j+1}")
                break

        if not inside_some_max:
            print(f"❌ Min {min_shape['type']} #{i+1} KHÔNG nằm trọn trong bất kỳ Max nào!")
            all_ok = False

    if len(list_max) == 0:
        print("✅ OK không tìm thấy lỗi (không có hình MAX)")
        return True

    print("✅ OK không tìm thấy lỗi" if all_ok else "❌Điểm dầu không được nằm ngoài phạm vi hình khối")
    return all_ok

# # ================== Demo chạy thử ==================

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
def read_file_json(patd:str):
    try:
        with open(patd,"r",encoding="utf-8") as f:
            data = json.load(f)
            return data
    except UnicodeDecodeError:
        print("Loi UTF-8 khong doc dc")
    except FileNotFoundError:
        print("Khong tim thay file")
    finally:
        print("Ket thuc")
        
        
def check_quantity(request_quantity:int,data:list):
    """Hàm này kiểm tra số lượng shapes gửi về có bằng request quantity không"""
    if data :
        get_key = list(data[0].keys())
        return True if len(get_key) == request_quantity else False
    else:
        print("Dữ liệu rỗng")
        return False
def check_unique(arr):
    return len(arr) == len(set(arr))
def check_name_in_shape_empyty(data_dict:dict):
    """Hàm này kiểm tra có dữ liệu nào bị rỗng  và dữ liệu tên min có bị trùng không tên hay không"""
    try:
        if data_dict:
            arr_shape = data_dict.get("shapes",-1)
            if arr_shape != -1:
                arr_check_duplicate  = []
                for shape in arr_shape:
                    exist_name_min = shape.get("ten_hinh_min",-1) 
                    exist_name_max = shape.get("ten_khung_max",-1) 
                    if(exist_name_min == -1 and exist_name_max == -1):
                        print("Một hình không có tên trong shape")
                        return False   
                    if (exist_name_min == -1 and exist_name_max == ""):
                        print("Có hình tên Rỗng trong shape")
                        return False
                    if (exist_name_max == -1 and exist_name_min == ""):
                        print("Có hình tên Rỗng trong shape")
                        return False
                    #   print("\nexist_name_min",exist_name_min)
                    #   print("\nexist_name_max",exist_name_max)
                    if exist_name_min != "" and exist_name_max == -1:
                        arr_check_duplicate.append(exist_name_min)    
                print("---Có Tên----")
                status = check_unique(arr_check_duplicate)
                if status:
                    print("---Không trùng---")
                else:
                    print("---Bị Trùng---")
                return status
    
            else:
                print("Không có thuộc tính Shapes")
                return False
        else:
            print("Dũ liệu Shape không tồn tại")
            return False
    except:
        print("Có lỗi trong quá trình kiểm tra tên trùng")
        return False
        



if __name__ == "__main__":
    data = read_file_json("shapes.json")
    # print("Dữ liệu JSON",data)
    print("check du lieu co phai so nguyen k")
    print("Kiểu dữ liệu :",type(data))
    length_oke = check_quantity(21,data)
    value = list(data[0].values())
    for shape in value:
        # print("\n",shape)   in tung shape  mot
        check_name_in_shape_empyty(shape)
        
    # print(value)
    
    
    
    
