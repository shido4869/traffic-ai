import sqlite3
import time
from collections import defaultdict

import cv2
from ultralytics import YOLO

#CẤU HÌNH
#SOURCE = 0                # 0 = webcam. Khi có video: "video.mp4"
#CLASSES = [0]             # 0 = người (test webcam). Giao thông: [2, 3, 5, 7]
#LINE_MODE = "vertical"

SOURCE = "video.mp4"
CLASSES = [2, 3, 5, 7]
LINE_MODE = "horizontal"

LINE_RATIO = 0.5          # vị trí vạch: 0.5 = giữa khung hình


model = YOLO("yolo11n.pt")
db = sqlite3.connect("traffic.db")
db.execute("CREATE TABLE IF NOT EXISTS counts(ts REAL, track_id INT, vehicle TEXT)")

last_pos = {}
counted = set()
totals = defaultdict(int)

results = model.track(source=SOURCE, stream=True, persist=True,
                      classes=CLASSES, verbose=False)

for r in results:
    frame = r.orig_img.copy()
    h, w = frame.shape[:2]

    if LINE_MODE == "vertical":
        line_pos = int(w * LINE_RATIO)
        cv2.line(frame, (line_pos, 0), (line_pos, h), (0, 0, 255), 2)
    else:
        line_pos = int(h * LINE_RATIO)
        cv2.line(frame, (0, line_pos), (w, line_pos), (0, 0, 255), 2)

    if r.boxes.id is not None:
        for box, tid, cls in zip(r.boxes.xyxy, r.boxes.id, r.boxes.cls):
            x1, y1, x2, y2 = map(int, box)
            tid = int(tid)
            name = model.names[int(cls)]
            pos = (x1 + x2) // 2 if LINE_MODE == "vertical" else (y1 + y2) // 2

            prev = last_pos.get(tid)
            crossed = prev is not None and (prev < line_pos <= pos or prev > line_pos >= pos)
            if crossed and tid not in counted:
                counted.add(tid)
                totals[name] += 1
                db.execute("INSERT INTO counts VALUES (?,?,?)", (time.time(), tid, name))
                db.commit()
            last_pos[tid] = pos

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{name} #{tid}", (x1, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    text = "  ".join(f"{k}: {v}" for k, v in totals.items()) or "0"
    cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
    cv2.imshow("traffic", frame)
    if cv2.waitKey(1) == 27:      # ESC để thoát
        break

cv2.destroyAllWindows()