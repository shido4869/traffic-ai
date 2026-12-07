from ultralytics import YOLO


SOURCE = 0

model = YOLO("yolo11n.pt")

if SOURCE == 0:
    # Thử bằng webcam: nhận diện mọi vật thể (người, điện thoại, ghế...)
    model.track(source=SOURCE, show=True)
else:
    # Dùng video giao thông: chỉ lấy ô tô, xe máy, xe buýt, xe tải
    model.track(source=SOURCE, show=True, classes=[2, 3, 5, 7])