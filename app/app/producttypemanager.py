from producttype import ProductType
from typing import Dict,Any,List
import json
import os
import func
class ProductTypeManager:
    NAME_FILE_SAVE_PRODUCTTYP = "Product_list.json"
    def __init__(self):
        self.product_types = {}
        self.path_product_list = None
        self.data = self.get_file_data()
        self.load_from_file()
    def load_from_file(self):
        print("📥 Đang tải dữ liệu từ file JSON...")
        for key in self.data.keys():
            type_id = self.data[key]["type_id"]
            type_name = self.data[key]["type_name"]
            product = ProductType(type_id, type_name)
            for point in self.data[key]["point_check"]:
                product.add_list_point(point["x"], point["y"], point["z"], point["brightness"])
            self.product_types[key] = product

        # print(f"✅ Đã load {len(self.product_types)} loại sản phẩm.")
        # self.show_all()
    def save_json_data(self, data_file_path:str):
        "Luu dữ liệu điểm vào đường link data data.json"
        try:
            dir_name = os.path.dirname(data_file_path)
            if dir_name and not os.path.exists(dir_name):
                os.makedirs(dir_name)
            with open(data_file_path, 'w', encoding='utf-8') as f:
                json.dump(self.return_data_dict_all(), f, ensure_ascii=False, indent=4)
            print(f"✅ Đã lưu dữ liệu JSON vào: {data_file_path}")
        except Exception as e:
            print(f"❌ Lỗi khi lưu dữ liệu JSON: {e}")
    def add_product_type(self, product_type:ProductType)->bool:
        """Thêm đối tượng ProductType vào danh 1 loại sản phẩm mới vào danh sách các ProductType để quản lý
        Kiểm tra type nếu trùng rồi thì trả về  False
        Trả về True nếu thêm thành công và print lỗi
        Trả về False nếu thêm không thành công và print lỗi
        """
        print(self.path_product_list)
        if not isinstance(product_type, ProductType):
            print("❌ Đối tượng phải là ProductType.")
            return False
        if product_type.type_id in self.product_types:
            print(f"⚠️ Loại  sản phẩm với ID '{product_type.type_id}' đã tồn tại. Không thể thêm mới.")
            return False
        self.product_types[product_type.type_id] = product_type
        print(f"✅ Đã thêm loại sản phẩm: {product_type.type_name}")
        try:
            
            self.save_json_data(self.path_product_list)
        except Exception as e:
            print(f"❌ Lỗi khi lưu JSON sau khi thêm: {e}")
        return True  
    def get_file_data(self)->Dict[str, Any]:
        """Trả về data sản phẩm hiện tại ở trong static/Product_list/data.json
           Trả về rỗng nếu không có dữ liệu trong file
        """
        try: 
            current_dir = os.path.dirname(os.path.abspath(__file__))
            dir_static = os.path.join(current_dir, "static")
            dir_static_name_product = os.path.join(dir_static,"Product_list")
            os.makedirs(dir_static_name_product, exist_ok=True)
            file_json = os.path.join(dir_static_name_product, "data.json")
            print(f"📂 Đường dẫn JSON đầy đủ: {file_json}")
            self.path_product_list = file_json   
            if not os.path.exists(file_json):
                with open(file_json, 'w', encoding='utf-8') as f:
                    json.dump({}, f, ensure_ascii=False, indent=4)
                    print(f"📄 Tạo file JSON mới: {file_json}")
                    return None 
            with open(file_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.data = data
                print("✅ Đọc JSON thành công")
                return data
        except Exception as e:
            print(f"❌ Lỗi đọc file JSON: {e}")
            return {}
    def get_list_id_product(self)->List[any]:
        """Trả về list danh sách các ID type trong file static/Product_list/data.json.
        Nếu không có trả về mảng rỗng
        """
        return [pt.type_id for pt in self.product_types.values()]
    def get_list_path_master(self)->List[any]:
        "Trả về danh sách đường dẫn đến các ảnh chứa master của các loại  trong /static/Master_photo"
        return [pt.path_img_master for pt in self.product_types.values()]
    def get_list_path_master_product_img_name(self,idtype:str)->List[Any]:
        """Trả về None nếu không tìm thấy ID Type nếu có trả về danh sách các đường dẫn ảnh của ID type đó"""
        name_id_find = idtype.strip()
        arr_id = self.get_list_id_product()
        if name_id_find in arr_id:
            path_idtype = self.product_types[f"{name_id_find}"].path_img_master
            path = func.get_path_from_static(path_idtype)
            arr_path_img= func.get_image_paths_from_folder(path)
            # print(arr_path_img)
            return arr_path_img
    def find_by_id(self, type_id:str):
        """Trả về đối tượng có id trùng với id nhập  nếu không có trả về -1"""
        return self.product_types.get(type_id,-1 )

    def get_list_point_find_id(self,type_id_product:str)->dict:
        """Lấy danh sách điểm tìm đc nếu trùng Product ID trả về dict gồm dict(list) nếu không có trả về dict rong"""
        result =  self.find_by_id(type_id_product)
        if result == -1:
            return  None
        else :
            return result.get_list_point()
    def get_product_name_find_id(self,type_id_product:str)->dict:
        """Lấy danh sách điểm tìm đc nếu trùng Product ID trả về None neu không thấy Trả về tên sản phẩm nếu thấy"""
        result =  self.find_by_id(type_id_product)
        if result == -1:
            return None
        else :
            return result.get_type_name()
   
                
            
            
#----------------------------------------------------------------------------------------------------------------------------
    def remove_product_type(self, type_id):
        if type_id in self.product_types:
            removed = self.product_types.pop(type_id)
            print(f"🗑️ Đã xoá loại sản phẩm: {removed.type_name}")
        else:
            print(f"⚠️ Không tìm thấy loại sản phẩm với ID: {type_id}")
    

    def find_by_name(self, name):
        for pt in self.product_types.values():
            if pt.type_name == name:
                return pt
        return None
    def show_all(self):
        if not self.product_types:
            print("❌ Chưa có loại sản phẩm nào.")
            return
        print("📦 Danh sách loại sản phẩm:")
        for pt in self.product_types.values():
            pt.show_product_type()
            print("-" * 40)
    def clear_all_types(self):
        self.product_types.clear()
        print("🧹 Đã xoá toàn bộ loại sản phẩm.")
    def get_all_ids(self):
        return list(self.product_types.keys())
    def get_all(self):
        return list(self.productS_types.values())
    def count(self):
        return len(self.product_types)
    def return_data_dict(self,type_id):
        if(self.find_by_id(type_id)  is not None):
             return self.find_by_id(type_id).protype_to_dict()
    def return_data_dict_all(self):
        result = {}
        for i in self.product_types.values():
            result[i.type_id] = i.protype_to_dict()
        # print(result)
        return result
    def get_all_ids_and_names(self):
        return {
            "list_id": [pt.type_id for pt in self.product_types.values()],
            "list_name": [pt.type_name for pt in self.product_types.values()]
        }

            
#----------------------------------------------------------------------------------------------------------------------------

            
        
# quanly =  ProductTypeManager()
# print(quanly.find_by_id("idtype1"))
# print(quanly.get_list_point_find_id("idtype1"))
# # path = quanly.get_list_path_master()
# # # path = quanly.get_list_id_product()
# # # print(path)
# # path  = quanly.get_list_path_master_product_img_name("idtype1")
# # print(path)


# # print(quanly.get_file_data())
# # # # # # Tạo các loại sản phẩm
# pt1 = ProductType("idtype4", "Loại A")
# pt2 = ProductType("idtype5", "Loại B")

# # # # # # # # # Thêm các điểm
# pt1.add_list_point(1, 2, 3, 10)
# pt1.add_list_point(4, 5, 6, 20)

# pt2.add_list_point(7, 8, 9, 30)
# pt2.add_list_point(10, 11, 12, 40)
# # # # # # # # # Thêm vào danh sách quản lý
# quanly.add_product_type(pt1)
# quanly.add_product_type(pt2)

# quanly.return_data_dict_all()
# pt3 = ProductType("idtype3", "Loại C")
# pt3.add_list_point(7, 8, 9, 30)
# pt3.add_list_point(10, 11, 12, 40)
# quanly.add_product_type(pt3)
# quanly.load_from_file()
# quanly.return_data_dict_all()
# # # # Hiển thị toàn bộ
# quanly.show_all()
# # quanly.show_all()
# quanly.load_from_file()
# quanly.remove_product_type("idtype1")
# print(quanly.return_data_dict("idtype2"))
# print(quanly.return_data_dict_all())
# print(quanly.get_file_data())
# print(quanly.return_data_dict_all())
# Hiển thị sau khi xóa



