# -*- coding: utf-8 -*-
import numpy as np


def classify_points(records):
    """
    Pure-Python/NumPy spatial QA engine.
    records: list of (index, x, y, is_valid)
    Returns: (clean_indices, flagged_list) where flagged_list is [(index, reason), ...]
    """
    seen_coords = set()
    valid_items = []
    flagged = []

    for idx, x_val, y_val, is_valid in records:
        if not is_valid or x_val is None or y_val is None:
            flagged.append((idx, "Invalid Geometry"))
            continue

        key = (round(float(x_val), 6), round(float(y_val), 6))
        if key in seen_coords:
            flagged.append((idx, "Duplicate"))
            continue

        seen_coords.add(key)
        valid_items.append((idx, float(x_val), float(y_val)))

    clean_indices = []
    if len(valid_items) >= 8:
        arr = np.array([(x_val, y_val) for _, x_val, y_val in valid_items], dtype=float)
        center = np.median(arr, axis=0)
        dists = np.hypot(arr[:, 0] - center[0], arr[:, 1] - center[1])
        q1, q3 = np.percentile(dists, [25, 75])
        iqr = q3 - q1
        upper = q3 + 2.5 * iqr if iqr > 0 else np.inf

        for (idx, _, _), dist in zip(valid_items, dists):
            if dist > upper:
                flagged.append((idx, "Spatial Outlier"))
            else:
                clean_indices.append(idx)
    else:
        clean_indices = [idx for idx, _, _ in valid_items]

    return clean_indices, flagged
