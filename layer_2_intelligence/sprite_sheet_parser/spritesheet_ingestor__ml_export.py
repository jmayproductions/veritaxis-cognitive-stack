import os
import json
from typing import List, Dict

def export_to_coco(frames: List[str], labels: List[str], bboxes: List[List[int]], output_path: str):
    """Export dataset to COCO format."""
    coco_data = {
        "images": [],
        "annotations": [],
        "categories": []
    }

    # Add categories
    category_map = {label: i + 1 for i, label in enumerate(set(labels))}
    for label, category_id in category_map.items():
        coco_data["categories"].append({"id": category_id, "name": label})

    # Add images and annotations
    for image_id, (frame, label, bbox) in enumerate(zip(frames, labels, bboxes)):
        coco_data["images"].append({"id": image_id, "file_name": os.path.basename(frame)})
        coco_data["annotations"].append({
            "id": image_id,
            "image_id": image_id,
            "category_id": category_map[label],
            "bbox": bbox,
            "area": bbox[2] * bbox[3],
            "iscrowd": 0
        })

    # Save to file
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(coco_data, f, indent=2)
    print(f"Exported dataset to COCO format at {output_path}.")

# Example usage
if __name__ == "__main__":
    frames = ["frame_001.png", "frame_002.png", "frame_003.png"]
    labels = ["walk", "idle", "attack"]
    bboxes = [[10, 10, 50, 50], [20, 20, 60, 60], [30, 30, 70, 70]]  # Example bounding boxes
    output_path = "output/coco_dataset.json"
    export_to_coco(frames, labels, bboxes, output_path)
