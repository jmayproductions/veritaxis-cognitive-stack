import numpy as np
import cv2

def slice_blob(mask):
    # Convert boolean mask to uint8
    mask_uint8 = mask.astype(np.uint8)  # Convert boolean mask to uint8
    
    # Find contours
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Get bounding boxes for each contour
    bounding_boxes = [cv2.boundingRect(c) for c in contours]
    
    return bounding_boxes

def slice_blob_adaptive(mask):
    # Convert boolean mask to uint8
    mask_uint8 = mask.astype(np.uint8)  # Convert boolean mask to uint8
    
    # Find contours
    contours, _ = cv2.findContours(mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Get bounding boxes for each contour
    bounding_boxes = [cv2.boundingRect(c) for c in contours]
    
    return bounding_boxes