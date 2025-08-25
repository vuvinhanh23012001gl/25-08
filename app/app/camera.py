import cv2
from producttypemanager import ProductTypeManager
from producttype import ProductType
class Camera:
    def __init__(self,name="Camera", device_id=0):
        self.name = name
        self.device_id = device_id
        self.cap = None
        self.frame = None
        self.timestamp = None
        self.connected = False

        # Default settings
        self.brightness = None
        self.contrast = None
        self.resolution = (640, 480)
        self.fps = 30
        #class product
         
    def open(self):
        if self.connected:
            print(f"⚠️ {self.name} đã được mở.")
            return
        print(f"🔌 Đang mở {self.name} (ID={self.device_id})...")
        self.cap = cv2.VideoCapture(self.device_id)
        if self.cap.isOpened():
            self.connected = True
            self._read_camera_settings()
            print(f"✅ Đã kết nối {self.name}")
        else:
            self.connected = False
            print(f"❌ Không thể mở {self.name} tại ID={self.device_id}")

    def _read_camera_settings(self):
        self.brightness = self.cap.get(cv2.CAP_PROP_BRIGHTNESS)
        self.contrast = self.cap.get(cv2.CAP_PROP_CONTRAST)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.resolution = (
            int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        )

    def configure(self, brightness=None, contrast=None, resolution=None, fps=None):
        if brightness is not None:
            self.set_brightness(brightness)
        if contrast is not None:
            self.set_contrast(contrast)
        if resolution is not None:
            self.set_resolution(*resolution)
        if fps is not None:
            self.set_fps(fps)

    def set_brightness(self, value):
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_BRIGHTNESS, value)
            self.brightness = self.cap.get(cv2.CAP_PROP_BRIGHTNESS)
            print(f"💡 Brightness: {self.brightness}")

    def set_contrast(self, value):
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_CONTRAST, value)
            self.contrast = self.cap.get(cv2.CAP_PROP_CONTRAST)
            print(f"🎚️ Contrast: {self.contrast}")

    def set_resolution(self, width, height):
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self.resolution = (width, height)
            print(f"📐 Resolution: {self.resolution}")

    def set_fps(self, value):
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_FPS, value)
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            print(f"🎞️ FPS: {self.fps}")

    def capture(self):
        if self.cap and self.connected and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame

    def status(self):
        print("📋 Trạng thái Camera:")
        print(f"🔌 Kết nối: {'Đã mở' if self.connected else 'Chưa mở'}")
        print(f"📷 Tên: {self.name}")
        print(f"🆔 ID: {self.device_id}")
        print(f"💡 Brightness: {self.brightness}")
        print(f"🎚️ Contrast: {self.contrast}")
        print(f"📐 Resolution: {self.resolution}")
        print(f"🎞️ FPS: {self.fps}")
    def show_live_and_capture(self,Manage_typroduct:ProductTypeManager,type_product:ProductType):
        detect_product = Manage_typroduct.find_by_name(type_product.type_name)
        if(detect_product is None):
            print("❌ Khong tim thay san pham de chup anh")
            return
        print("💡San Pham co trong danh sach hehe")
        if not self.cap or not self.cap.isOpened():
            print("❌ Camera chưa được mở.")
            return
        print("📺 Đang hiển thị hình ảnh. Nhấn 'q' để thoát. Nhấn 'c' để chụp ảnh.")
        index_image = 0
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("⚠️ Không đọc được khung hình.")
                break
            cv2.imshow(self.name, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                lent_lst_point = type_product.return_lent_poit_of_product()
                if (lent_lst_point > index_image):
                     index_image = index_image + 1
                     type_product.capture_image_for_point(index_image,frame)
                pass
    def start_camera(self):
        if not self.cap or not self.cap.isOpened():
            print("❌ Camera chưa được mở.")
            return False

        print("📺 Camera đã sẵn sàng.")
        return True

    def read_and_show_frame(self):
        if not self.cap or not self.cap.isOpened():
            print("❌ Camera chưa mở hoặc bị mất kết nối.")
            return False

        ret, frame = self.cap.read()
        if not ret:
            print("⚠️ Không đọc được khung hình.")
            return False

        cv2.imshow(self.name, frame)

        # Trả về True nếu vẫn đang chạy, False nếu cần dừng (nhấn 'q')
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            return False

        return True

    def stop_camera(self):
        print("🛑 Đóng cửa sổ hiển thị camera.")
        cv2.destroyAllWindows()



# Loai_1  = ProductType("1", "Loai1")     
# Loai_1.add_list_point(1, 2, 3, 10)
# Loai_1.add_list_point(1, 2, 3, 10)
# Loai_1.add_list_point(1, 2, 3, 10)
# Loai_1.add_list_point(1, 2, 3, 10)
# Loai_1.add_list_point(1, 2, 3, 10)
# Loai_1.add_list_point(1, 2, 3, 10)

# Loai_2  = ProductType("2", "Loai2")
# Loai_2.add_list_point(1, 2, 3, 10)
# Loai_2.add_list_point(1, 2, 3, 10)
# Loai_2.add_list_point(1, 2, 3, 10)
# Loai_2.add_list_point(1, 2, 3, 10)
# Loai_2.add_list_point(1, 2, 3, 10)
# Loai_2.add_list_point(1, 2, 3, 10)

# manager = ProductTypeManager()
# manager.add_product_type(Loai_1)
# manager.add_product_type(Loai_2)
# manager.show_all()


# if __name__ == "__main__":
#     cam = Camera()
#     cam.open()
#     cam.configure(resolution=(1280, 720), fps=30)
#     cam.status()
#     cam.show_live_and_capture(manager,Loai_2)