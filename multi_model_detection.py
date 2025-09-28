import os
import cv2
from ultralytics import YOLO
from pathlib import Path
import numpy as np

def ensemble_detection(image_path, models, conf_threshold=0.1):
    """
    Run ensemble detection using multiple models and combine results.
    """
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Could not load image: {image_path}")
        return []

    h, w = img.shape[:2]

    all_detections = []

    for model in models:
        results = model(img, conf=conf_threshold)
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                cls = int(box.cls[0].cpu().numpy())
                conf = float(box.conf[0].cpu().numpy())

                # Convert to normalized format
                x_center = ((x1 + x2) / 2) / w
                y_center = ((y1 + y2) / 2) / h
                width = (x2 - x1) / w
                height = (y2 - y1) / h

                all_detections.append({
                    'class': cls,
                    'confidence': conf,
                    'bbox': [x_center, y_center, width, height],
                    'model': model.model_name if hasattr(model, 'model_name') else 'unknown'
                })

    # Simple NMS-like combination: keep detections with highest confidence for each class
    combined = {}
    for det in all_detections:
        key = (det['class'], tuple(det['bbox']))  # Use bbox as key for uniqueness
        if key not in combined or det['confidence'] > combined[key]['confidence']:
            combined[key] = det

    return list(combined.values())

def draw_detections(img, detections, class_names):
    """
    Draw bounding boxes on the image.
    """
    for det in detections:
        cls = det['class']
        conf = det['confidence']
        x_center, y_center, width, height = det['bbox']
        h, w = img.shape[:2]

        x1 = int((x_center - width/2) * w)
        y1 = int((y_center - height/2) * h)
        x2 = int((x_center + width/2) * w)
        y2 = int((y_center + height/2) * h)

        label = f"{class_names.get(cls, 'unknown')} {conf:.2f}"
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(img, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    return img

def main():
    # Load models
    model1 = YOLO('yolov5s.pt')  # YOLOv5 small
    model1.model_name = 'YOLOv5s'
    model2 = YOLO('yolov8n.pt')  # YOLOv8 nano
    model2.model_name = 'YOLOv8n'
    models = [model1, model2]

    # COCO class names (simplified)
    class_names = {
        0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle', 4: 'airplane', 5: 'bus',
        6: 'train', 7: 'truck', 8: 'boat', 9: 'traffic light', 10: 'fire hydrant',
        11: 'stop sign', 12: 'parking meter', 13: 'bench', 14: 'bird', 15: 'cat',
        16: 'dog', 17: 'horse', 18: 'sheep', 19: 'cow', 20: 'elephant', 21: 'bear',
        22: 'zebra', 23: 'giraffe', 24: 'backpack', 25: 'umbrella', 26: 'handbag',
        27: 'tie', 28: 'suitcase', 29: 'frisbee', 30: 'skis', 31: 'snowboard',
        32: 'sports ball', 33: 'kite', 34: 'baseball bat', 35: 'baseball glove',
        36: 'skateboard', 37: 'surfboard', 38: 'tennis racket', 39: 'bottle',
        40: 'wine glass', 41: 'cup', 42: 'fork', 43: 'knife', 44: 'spoon',
        45: 'bowl', 46: 'banana', 47: 'apple', 48: 'sandwich', 49: 'orange',
        50: 'broccoli', 51: 'carrot', 52: 'hot dog', 53: 'pizza', 54: 'donut',
        55: 'cake', 56: 'chair', 57: 'couch', 58: 'potted plant', 59: 'bed',
        60: 'dining table', 61: 'toilet', 62: 'tv', 63: 'laptop', 64: 'mouse',
        65: 'remote', 66: 'keyboard', 67: 'cell phone', 68: 'microwave', 69: 'oven',
        70: 'toaster', 71: 'sink', 72: 'refrigerator', 73: 'book', 74: 'clock',
        75: 'vase', 76: 'scissors', 77: 'teddy bear', 78: 'hair drier', 79: 'toothbrush'
    }

    # Process images in current directory
    base_dir = '.'
    output_dir = 'detected_images'
    os.makedirs(output_dir, exist_ok=True)

    for img_file in Path(base_dir).rglob('*'):
        if img_file.is_file() and img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            print(f"Processing {img_file}")
            detections = ensemble_detection(str(img_file), models)

            # Load and draw on image
            img = cv2.imread(str(img_file))
            if img is not None:
                img_with_dets = draw_detections(img, detections, class_names)
                output_path = os.path.join(output_dir, f"detected_{img_file.name}")
                cv2.imwrite(output_path, img_with_dets)
                print(f"Saved detected image to {output_path}")

if __name__ == "__main__":
    main()