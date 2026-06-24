
import sys
import os

print("Checking environment...")

try:
    import torch
    print(f"Torch version: {torch.__version__}")
except ImportError as e:
    print(f"Error importing torch: {e}")

try:
    import yolov5
    print(f"YOLOv5 imported successfully. Path: {yolov5.__file__}")
except ImportError as e:
    print(f"Error importing yolov5: {e}")

try:
    import segment_anything
    print(f"Segment Anything imported successfully.")
except ImportError as e:
    print(f"Error importing segment_anything: {e}")

try:
    from yolov5 import load
    print("from yolov5 import load successful")
except ImportError as e:
    print(f"Error loading yolov5.load: {e}")

# Check if model paths are accessible
weights_dir = 'application/net/weights'
print("\nChecking weights:")
models = ['yolov5.pt', 'sam_vit_b_01ec64.pth', 'tongue_color.pth']
for m in models:
    path = os.path.join(weights_dir, m)
    if os.path.exists(path):
        print(f"Found {m}")
    else:
        print(f"MISSING {m}")
