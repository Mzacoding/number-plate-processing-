import cv2
import numpy as np
import imutils
import base64
import pytesseract
import sys

def detect_plate_from_image(base64_image_data):
    """
    Detects and extracts a license plate from a Base64 encoded image.
    Returns the detected plate text and a Base64 encoded cropped image of the plate.
    """
    try:
        # Decode the Base64 image data
        image_bytes = base64.b64decode(base64_image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None or img.size == 0:
            print("[plate_detector.py] Error: OpenCV failed to decode the image. The Base64 data is likely corrupted.", file=sys.stderr)
            return "Image decoding failed", ""

    except base64.binascii.Error:
        print("[plate_detector.py] Error: Invalid Base64 string. Cannot decode image.", file=sys.stderr)
        return "Base64 decoding failed", ""
    except Exception as e:
        print(f"[plate_detector.py] An unexpected error occurred during image decoding: {e}", file=sys.stderr)
        return "An unexpected error occurred", ""

    # --- Preprocessing and Plate Detection ---
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    bfilrer = cv2.bilateralFilter(gray, 11, 17, 170)
    edge = cv2.Canny(bfilrer, 30, 200)

    keypoints = cv2.findContours(edge.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = imutils.grab_contours(keypoints)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    location = None
    for contour in contours:
        perimeter=cv2.arcLength(contour,True)
        appr = cv2.approxPolyDP(contour, 0.02*perimeter, True)
        if len(appr) == 4:
            location = appr
            break
    
    if location is None:
        print("No plate could be detected.")
        return "No plate detected", ""

    mask = np.zeros(gray.shape, np.uint8)
    cv2.drawContours(mask, [location], 0, 255, -1)
    
    (x, y) = np.where(mask == 255)
    (x1, y1) = (np.min(x), np.min(y))
    (x2, y2) = (np.max(x), np.max(y))
    
    crop_img_color = img[x1:x2+1, y1:y2+1]
    
    crop_img_gray=cv2.cvtColor(crop_img_color,cv2.COLOR_BGR2GRAY)
    crop_img_gray=cv2.bilateralFilter(crop_img_gray,15,17,17)
    # --- OCR Preprocessing for Tesseract ---
    _, thresh_img = cv2.threshold(crop_img_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    

    # Configure Tesseract to look for a single line of text
    custom_config = r'--oem 3 --psm 8'
    plate_text = pytesseract.image_to_string(thresh_img, config=custom_config)

    # Clean up the OCR result
    plate_text = "".join(plate_text.split()).strip()

    # --- Re-encode the cropped image to Base64 ---
    _, buffer = cv2.imencode('.jpg', crop_img_color)
    cropped_base64 = base64.b64encode(buffer).decode('utf-8')
    
    return plate_text, cropped_base64
