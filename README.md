# Traffic Camera Image Collector and Multi-Model Object Detection

This project collects images from traffic camera URLs and performs comprehensive object detection using an ensemble of deep learning models (YOLOv5 and YOLOv8) to identify all objects in the images.

## Setup

1. Install Python 3.8 or higher if not already installed.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Image Collection

1. Edit the `urls` list in `traffic_camera_collector.py` to include actual traffic camera URLs.
2. Run the script:
   ```
   python traffic_camera_collector.py
   ```

The script collects images every 10 minutes (600 seconds) by default.

## Multi-Model Object Detection

After collecting some images:

1. Run comprehensive object detection on collected images:
   ```
   python multi_model_detection.py
   ```

This uses an ensemble of YOLOv5 and YOLOv8 models to detect all objects (from COCO dataset: people, vehicles, animals, furniture, etc.) in the images. Results are saved as annotated images in the `detected_images` folder.

## Features

- **Ensemble Detection**: Combines predictions from multiple models for better accuracy and coverage.
- **All Objects**: Detects 80+ object categories, not limited to vehicles.
- **Automatic Processing**: Processes all images in the current directory recursively.

## Output

- Annotated images with bounding boxes and labels are saved in `detected_images/`.
- Each detection includes class name, confidence score, and model source.

## Customization

- Modify `multi_model_detection.py` to add more models or adjust confidence thresholds.
- Update class names or add custom models as needed.
   ```
   python fine_tune_yolo.py
   ```

5. **Update detection script** to use your fine-tuned model: `YOLO('runs/detect/vehicle_detection_finetuned/weights/best.pt')`

## Iterative Self-Training

For automated improvement through self-supervised learning:

```
python iterative_training.py
```

This script:
- Runs detection on all collected images
- Uses high-confidence detections as training labels
- Trains the model on these pseudo-labels
- Repeats for 100 iterations (adjustable)
- Each iteration builds on the previous model's improvements

**Warning**: This can lead to error accumulation. Monitor results and consider manual labeling for critical applications.

## Notes

- Images are saved in folders named after sanitized URLs
- Detection results include confidence scores and bounding boxes
- Adjust confidence thresholds and classes in the code as needed