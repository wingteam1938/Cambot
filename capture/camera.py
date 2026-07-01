import cv2
import io
import time

def capture_image(device_id=0):
    """Capture single image from camera device."""
    cap = cv2.VideoCapture(device_id)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera device {device_id}")
    
    time.sleep(0.5)  # Allow camera to warm up
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        raise RuntimeError("Failed to capture frame")
    
    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return io.BytesIO(buffer.tobytes())

def record_video(duration=10, device_id=0, fps=20):
    """Record short video clip."""
    cap = cv2.VideoCapture(device_id)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open camera device {device_id}")
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter('capture.mp4', fourcc, fps, 
                          (int(cap.get(3)), int(cap.get(4))))
    
    start = time.time()
    while time.time() - start < duration:
        ret, frame = cap.read()
        if ret:
            out.write(frame)
        else:
            break
    
    cap.release()
    out.release()
    
    with open('capture.mp4', 'rb') as f:
        return io.BytesIO(f.read())
