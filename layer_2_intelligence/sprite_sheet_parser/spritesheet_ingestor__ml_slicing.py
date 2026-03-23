import cv2
import numpy as np
import os
from typing import List, Tuple


def load_yolo_model(weights_path: str, config_path: str, labels_path: str):
    """Load YOLO model from disk."""
    net = cv2.dnn.readNetFromDarknet(config_path, weights_path)
    with open(labels_path, "r") as f:
        labels = f.read().strip().split("\n")
    return net, labels


def detect_sprites_yolo(image: np.ndarray, net, labels: List[str], conf_threshold: float = 0.5, nms_threshold: float = 0.4) -> List[Tuple[int, int, int, int]]:
    """Detect sprites using YOLO and return bounding boxes."""
    h, w = image.shape[:2]
    blob = cv2.dnn.blobFromImage(image, 1 / 255.0, (416, 416), swapRB=True, crop=False)
    net.setInput(blob)
    layer_names = net.getLayerNames()
    unconnected = net.getUnconnectedOutLayers()
    output_layers = [layer_names[i[0] - 1] for i in unconnected]
    layer_outputs = net.forward(output_layers)

    boxes = []
    confidences = []
    class_ids = []

    for output in layer_outputs:
        for detection in output:
            scores = detection[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]
            if confidence > conf_threshold:
                box = detection[0:4] * np.array([w, h, w, h])
                (center_x, center_y, width, height) = box.astype("int")
                x = int(center_x - (width / 2))
                y = int(center_y - (height / 2))
                boxes.append([x, y, int(width), int(height)])
                confidences.append(float(confidence))
                class_ids.append(class_id)

    indices = cv2.dnn.NMSBoxes(boxes, confidences, conf_threshold, nms_threshold)
    return [boxes[i[0]] for i in indices]


def slice_with_yolo(image: np.ndarray, boxes: List[Tuple[int, int, int, int]]) -> List[np.ndarray]:
    """Slice sprite sheet into frames using YOLO-detected bounding boxes."""
    frames = []
    for (x, y, w, h) in boxes:
        frame = image[y:y+h, x:x+w]
        frames.append(frame)
    return frames
