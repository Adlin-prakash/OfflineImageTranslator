from pathlib import Path
from typing import Dict, List

import cv2
import numpy as np


class ImageEditService:

    # ====================================================
    # Create precise text mask
    # ====================================================

    def create_mask(
        self,
        image_path: str,
        translations: List[Dict],
    ):

        image = cv2.imread(
            image_path
        )

        if image is None:

            raise FileNotFoundError(
                f"Unable to read image: {image_path}"
            )

        height, width = image.shape[:2]

        mask = np.zeros(
            (height, width),
            dtype=np.uint8,
        )

        for item in translations:

            # ------------------------------------------------
            # Don't remove text already in target language.
            # ------------------------------------------------

            if (
                item.get("language")
                == "en"
            ):
                continue

            # ------------------------------------------------
            # Prefer actual OCR polygons.
            # ------------------------------------------------

            polygons = item.get(
                "polygons",
                [],
            )

            if polygons:

                for polygon in polygons:

                    self._add_polygon_to_mask(
                        mask,
                        polygon,
                        width,
                        height,
                    )

            else:

                # ------------------------------------------------
                # Fallback to bounding box.
                # ------------------------------------------------

                box = item["box"]

                self._add_box_to_mask(
                    mask,
                    box,
                    width,
                    height,
                )

        # ----------------------------------------------------
        # Expand mask slightly.
        # ----------------------------------------------------

        # This removes small leftover pixels around
        # the edges of the original characters.
        kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE,
            (5, 5),
        )

        mask = cv2.dilate(
            mask,
            kernel,
            iterations=1,
        )

        return image, mask

    # ====================================================
    # Add OCR polygon
    # ====================================================

    def _add_polygon_to_mask(
        self,
        mask,
        polygon,
        width,
        height,
    ):

        if not polygon:
            return

        points = []

        for point in polygon:

            if len(point) < 2:
                continue

            x = max(
                0,
                min(
                    width - 1,
                    int(point[0]),
                ),
            )

            y = max(
                0,
                min(
                    height - 1,
                    int(point[1]),
                ),
            )

            points.append(
                [x, y]
            )

        if len(points) < 3:
            return

        points = np.array(
            points,
            dtype=np.int32,
        )

        cv2.fillPoly(
            mask,
            [points],
            255,
        )

    # ====================================================
    # Fallback rectangle mask
    # ====================================================

    def _add_box_to_mask(
        self,
        mask,
        box,
        width,
        height,
    ):

        x1 = max(
            0,
            int(box["x1"]),
        )

        y1 = max(
            0,
            int(box["y1"]),
        )

        x2 = min(
            width - 1,
            int(box["x2"]),
        )

        y2 = min(
            height - 1,
            int(box["y2"]),
        )

        if x2 <= x1 or y2 <= y1:
            return

        cv2.rectangle(
            mask,
            (x1, y1),
            (x2, y2),
            255,
            thickness=-1,
        )

    # ====================================================
    # Inpainting
    # ====================================================

    def inpaint(
        self,
        image: np.ndarray,
        mask: np.ndarray,
    ):

        result = cv2.inpaint(
            image,
            mask,
            5,
            cv2.INPAINT_TELEA,
        )

        return result

    # ====================================================
    # Save image
    # ====================================================

    def save_image(
        self,
        image: np.ndarray,
        output_path: str,
    ):

        success = cv2.imwrite(
            output_path,
            image,
        )

        if not success:

            raise RuntimeError(
                f"Failed to save image: {output_path}"
            )

        return Path(
            output_path
        )