from ultralytics import YOLO
import torch
import cv2
import pathlib
import platform
from sort.sort import *
import numpy as np
from util import get_car,read_license_plate,write_csv

vehicle_tracker = Sort() # tracking obj

if platform.system() == 'Windows':
    # Override PosixPath to WindowsPath for compatibility
    pathlib.PosixPath = pathlib.WindowsPath

results = {}

coco = YOLO('yolov8n.pt') # for vehicle detection
number_plate_detector = torch.hub.load('ultralytics/yolov5', 'custom', path='best.pt')


cap = cv2.VideoCapture("2.mp4")
vehicles = [2,3,5,7]
flag = True
frm_no = 0
max_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

while frm_no < max_frames:
    ret, frame = cap.read()
    if not ret:
        print(f"End of video or can't read frame {frm_no}")
        break
    frm_no +=1

    if flag:
        results[frm_no] = {}
        # for vehicle detection
        detections = coco(frame)[0]
        detections_ = []
        for detection in detections.boxes.data.tolist():
            x1, y1, x2, y2,score, class_id = detection
            if int(class_id) in vehicles:
                detections_.append([x1, y1, x2, y2, score])

    # tracking of vehicles
        track_ids = vehicle_tracker.update(np.asarray(detections_)) # it will get an id for vehicles

    # detecting plates
        plates = number_plate_detector(frame)
        for *box, conf, cls in plates.xyxy[0]:
            x1, y1, x2, y2 = map(int, box)

            xcar1,ycar1,xcar2,ycar2,car_id =get_car([x1, y1, x2, y2, conf, cls],track_ids) # this will asign plates to the particular car

            if car_id != -1:
                # croping the license plate
                cropped_plate = frame[int(y1):int(y2),int(x1):int(x2),:]

                cropped_plate_gray = cv2.cvtColor(cropped_plate,cv2.COLOR_BGR2GRAY)
                _,cropped_plate_thresh = cv2.threshold(cropped_plate_gray,64,255,cv2.THRESH_BINARY_INV)
                
                # now reading the license plate

                license_plate_text , license_plate_text_score = read_license_plate(cropped_plate_thresh)

                if license_plate_text is not None:
                    results[frm_no][car_id] = {"car":{"bbox":[xcar1,ycar1,xcar2,ycar2]},
                                            "license_plate":{"bbox":[x1, y1, x2, y2],
                                                        "text":license_plate_text,
                                                        "bbox_score":conf,
                                                        "text_score":license_plate_text_score}}
                


cap.release()
cv2.destroyAllWindows()
write_csv(results,"./test.csv")
print("CSV saved.")