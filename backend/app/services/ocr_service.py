# ============================================================
# ocr_service.py
# ============================================================

import os
import math
import re

from typing import Any, Dict, List, Optional, Tuple


# ============================================================
# Paddle / PaddleOCR CPU compatibility
# ============================================================

# IMPORTANT:
# These MUST be set before importing PaddleOCR.

os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["FLAGS_use_onednn"] = "0"
os.environ["FLAGS_enable_pir_api"] = "0"


from paddleocr import PaddleOCR


class OCRService:
    """
    Multilingual OCR service for manga/webtoon images.

    Supported OCR:
        - Japanese
        - Korean

    The image is passed through both OCR models because a manga/webtoon
    page can contain mixed scripts.

    Important:
        The Japanese OCR model can sometimes produce a false detection
        over Korean text. Therefore duplicate removal is script-aware:
        Korean text is not discarded just because the Japanese OCR model
        found another box in the same area.

    Output fields:
        text
        confidence
        box
        polygon
        orientation
        angle
        language_hint
    """

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        print()
        print("======================================")
        print("Loading OCR models...")
        print("======================================")

        # ----------------------------------------------------
        # Japanese OCR
        # ----------------------------------------------------

        print()
        print("Loading Japanese OCR model...")

        self.japanese_ocr = PaddleOCR(
            lang="japan",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            enable_mkldnn=False,
        )

        print("Japanese OCR model loaded.")

        # ----------------------------------------------------
        # Korean OCR
        # ----------------------------------------------------

        print()
        print("Loading Korean OCR model...")

        self.korean_ocr = PaddleOCR(
            lang="korean",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False,
            enable_mkldnn=False,
        )

        print("Korean OCR model loaded.")

        print()
        print("======================================")
        print("OCR models loaded successfully.")
        print("Supported OCR:")
        print("  - Japanese")
        print("  - Korean")
        print("======================================")
        print()

    # ========================================================
    # PUBLIC METHOD
    # ========================================================

    def extract_text(
        self,
        image_path: str,
    ) -> List[Dict[str, Any]]:

        if not image_path:
            raise ValueError("Image path cannot be empty.")

        if not os.path.exists(image_path):
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        print()
        print("======================================")
        print("Running multilingual OCR")
        print("======================================")
        print(f"Image: {image_path}")

        # ====================================================
        # JAPANESE OCR
        # ====================================================

        print()
        print("Running Japanese OCR...")

        japanese_detections = self._run_ocr(
            self.japanese_ocr,
            image_path,
            "ja",
        )

        print(
            f"Japanese OCR detected "
            f"{len(japanese_detections)} regions."
        )

        # ====================================================
        # KOREAN OCR
        # ====================================================

        print()
        print("Running Korean OCR...")

        korean_detections = self._run_ocr(
            self.korean_ocr,
            image_path,
            "ko",
        )

        print(
            f"Korean OCR detected "
            f"{len(korean_detections)} regions."
        )

        # ====================================================
        # MERGE
        # ====================================================

        all_detections = (
            japanese_detections
            + korean_detections
        )

        print()
        print(
            "Total OCR detections before "
            f"duplicate removal: {len(all_detections)}"
        )

        # ====================================================
        # SCRIPT NORMALIZATION
        # ====================================================

        # The OCR model is the primary language hint, but the actual
        # Unicode characters are a useful safety check.
        for detection in all_detections:
            self._normalize_language_hint(detection)

        # ====================================================
        # REMOVE DUPLICATES
        # ====================================================

        detections = self._remove_duplicates(
            all_detections
        )

        print(
            "Total OCR detections after "
            f"duplicate removal: {len(detections)}"
        )

        # ====================================================
        # SORT
        # ====================================================

        detections.sort(
            key=lambda item: (
                item["box"]["y1"],
                item["box"]["x1"],
            )
        )

        # ====================================================
        # DEBUG
        # ====================================================

        print()
        print("======================================")
        print(
            f"OCR detected {len(detections)} "
            "usable text regions."
        )
        print("======================================")

        for index, detection in enumerate(
            detections,
            start=1,
        ):
            print(
                f"[OCR {index}] "
                f"language_hint="
                f"{detection.get('language_hint')} "
                f"text="
                f"{detection.get('text')!r} "
                f"confidence="
                f"{detection.get('confidence', 0):.4f} "
                f"orientation="
                f"{detection.get('orientation')} "
                f"angle="
                f"{detection.get('angle', 0):.2f}"
            )

        print()

        return detections

    # ========================================================
    # RUN ONE OCR MODEL
    # ========================================================

    def _run_ocr(
        self,
        ocr_model,
        image_path: str,
        language_hint: str,
    ) -> List[Dict[str, Any]]:

        detections: List[Dict[str, Any]] = []

        try:
            results = ocr_model.predict(
                image_path
            )

        except Exception as error:

            print()
            print(
                f"OCR failed for {language_hint}:"
            )
            print(repr(error))
            print()

            return detections

        # ----------------------------------------------------
        # Process PaddleOCR results
        # ----------------------------------------------------

        for result in results:

            result_data = self._to_dict(result)

            if not result_data:
                continue

            # =================================================
            # TEXT
            # =================================================

            rec_texts = result_data.get(
                "rec_texts",
                [],
            )

            if rec_texts is None:
                rec_texts = []

            # =================================================
            # SCORES
            # =================================================

            rec_scores = result_data.get(
                "rec_scores",
                [],
            )

            if rec_scores is None:
                rec_scores = []

            # =================================================
            # BOXES
            # =================================================

            rec_boxes = result_data.get(
                "rec_boxes",
                [],
            )

            if rec_boxes is None:
                rec_boxes = []

            # =================================================
            # RECOGNITION POLYGONS
            # =================================================

            rec_polys = result_data.get(
                "rec_polys",
                [],
            )

            if rec_polys is None:
                rec_polys = []

            # =================================================
            # DETECTION POLYGONS
            # =================================================

            dt_polys = result_data.get(
                "dt_polys",
                [],
            )

            if dt_polys is None:
                dt_polys = []

            # =================================================
            # CHOOSE POLYGONS
            # =================================================

            polygons = []

            try:
                if len(rec_polys) > 0:
                    polygons = rec_polys
                elif len(dt_polys) > 0:
                    polygons = dt_polys
            except (TypeError, ValueError):
                polygons = []

            # =================================================
            # NUMBER OF TEXTS
            # =================================================

            try:
                text_count = len(rec_texts)
            except (TypeError, ValueError):
                text_count = 0

            # =================================================
            # EACH TEXT
            # =================================================

            for index in range(text_count):

                # ------------------------------------------------
                # TEXT
                # ------------------------------------------------

                try:
                    raw_text = rec_texts[index]
                except (IndexError, TypeError):
                    continue

                if raw_text is None:
                    continue

                text = str(raw_text).strip()

                if not text:
                    continue

                # ------------------------------------------------
                # CONFIDENCE
                # ------------------------------------------------

                confidence = 0.0

                try:
                    if index < len(rec_scores):
                        confidence = float(
                            rec_scores[index]
                        )
                except (
                    TypeError,
                    ValueError,
                    IndexError,
                ):
                    confidence = 0.0

                # ------------------------------------------------
                # POLYGON
                # ------------------------------------------------

                polygon = None

                try:
                    if index < len(polygons):
                        polygon = self._convert_polygon(
                            polygons[index]
                        )
                except (
                    TypeError,
                    IndexError,
                    ValueError,
                ):
                    polygon = None

                # ------------------------------------------------
                # BOX
                # ------------------------------------------------

                box = None

                try:
                    if index < len(rec_boxes):
                        box = self._convert_box(
                            rec_boxes[index]
                        )
                except (
                    TypeError,
                    IndexError,
                    ValueError,
                ):
                    box = None

                # ------------------------------------------------
                # Create box from polygon
                # ------------------------------------------------

                if (
                    box is None
                    and polygon is not None
                    and len(polygon) > 0
                ):
                    box = self._polygon_to_box(
                        polygon
                    )

                # ------------------------------------------------
                # No geometry = cannot render/translate safely
                # ------------------------------------------------

                if box is None:
                    continue

                # ------------------------------------------------
                # Orientation
                # ------------------------------------------------

                orientation, angle = (
                    self._detect_orientation(
                        box=box,
                        polygon=polygon,
                        text=text,
                    )
                )

                detection = {
                    "text": text,
                    "confidence": confidence,
                    "box": box,
                    "polygon": polygon,
                    "orientation": orientation,
                    "angle": angle,

                    # Model that produced this result.
                    "language_hint": language_hint,
                }

                # ------------------------------------------------
                # Script information
                # ------------------------------------------------

                detection["script"] = (
                    self._detect_script(text)
                )

                detection["script_score"] = (
                    self._script_score(
                        text,
                        language_hint,
                    )
                )

                detections.append(
                    detection
                )

        return detections

    # ========================================================
    # SCRIPT DETECTION
    # ========================================================

    @staticmethod
    def _detect_script(text: str) -> str:
        """
        Detect the dominant script in OCR text.

        Returns:
            korean
            japanese
            latin
            mixed
            unknown
        """

        if not text:
            return "unknown"

        korean = 0
        japanese = 0
        latin = 0

        for char in text:

            code = ord(char)

            # Hangul syllables / Jamo / compatibility Jamo.
            if (
                0x1100 <= code <= 0x11FF
                or 0x3130 <= code <= 0x318F
                or 0xA960 <= code <= 0xA97F
                or 0xAC00 <= code <= 0xD7AF
                or 0xD7B0 <= code <= 0xD7FF
            ):
                korean += 1

            # Hiragana.
            elif 0x3040 <= code <= 0x309F:
                japanese += 1

            # Katakana.
            elif 0x30A0 <= code <= 0x30FF:
                japanese += 1

            # CJK unified ideographs.
            elif 0x3400 <= code <= 0x4DBF:
                japanese += 1

            elif 0x4E00 <= code <= 0x9FFF:
                japanese += 1

            # Latin.
            elif (
                0x0041 <= code <= 0x005A
                or 0x0061 <= code <= 0x007A
            ):
                latin += 1

        total = korean + japanese + latin

        if total == 0:
            return "unknown"

        if korean > 0 and japanese > 0:
            return "mixed"

        if korean > 0:
            return "korean"

        if japanese > 0:
            return "japanese"

        if latin > 0:
            return "latin"

        return "unknown"

    # ========================================================
    # SCRIPT SCORE
    # ========================================================

    @staticmethod
    def _script_score(
        text: str,
        language_hint: str,
    ) -> float:
        """
        Score how compatible OCR text is with the model that produced it.

        This is used mainly to stop the Japanese OCR model from winning
        over the Korean OCR model when both models detect the same region.
        """

        if not text:
            return 0.0

        korean = 0
        japanese = 0
        latin = 0

        for char in text:

            code = ord(char)

            if (
                0x1100 <= code <= 0x11FF
                or 0x3130 <= code <= 0x318F
                or 0xA960 <= code <= 0xA97F
                or 0xAC00 <= code <= 0xD7AF
                or 0xD7B0 <= code <= 0xD7FF
            ):
                korean += 1

            elif (
                0x3040 <= code <= 0x309F
                or 0x30A0 <= code <= 0x30FF
                or 0x3400 <= code <= 0x4DBF
                or 0x4E00 <= code <= 0x9FFF
            ):
                japanese += 1

            elif (
                0x0041 <= code <= 0x005A
                or 0x0061 <= code <= 0x007A
            ):
                latin += 1

        relevant = korean + japanese + latin

        if relevant == 0:
            return 0.0

        if language_hint == "ko":
            return korean / relevant

        if language_hint == "ja":
            return japanese / relevant

        return 0.0

    # ========================================================
    # NORMALIZE LANGUAGE HINT
    # ========================================================

    def _normalize_language_hint(
        self,
        detection: Dict[str, Any],
    ) -> None:
        """
        Keep the OCR model hint, but correct obvious script mismatches.

        Example:
            Japanese OCR may accidentally recognize Korean characters.
            In that case mark the detection as Korean.
        """

        text = str(
            detection.get("text", "")
        ).strip()

        if not text:
            return

        script = self._detect_script(text)

        detection["script"] = script

        if script == "korean":
            detection["language_hint"] = "ko"

        elif script == "japanese":
            detection["language_hint"] = "ja"

        elif script == "mixed":
            # Preserve the model hint for mixed Japanese/Korean text.
            if detection.get("language_hint") not in {
                "ja",
                "ko",
            }:
                detection["language_hint"] = "unknown"

        detection["script_score"] = (
            self._script_score(
                text,
                detection.get(
                    "language_hint",
                    "unknown",
                ),
            )
        )

    # ========================================================
    # CONVERT PADDLE RESULT TO DICT
    # ========================================================

    def _to_dict(
        self,
        result,
    ) -> Dict[str, Any]:

        # ----------------------------------------------------
        # PaddleOCR result object
        # ----------------------------------------------------

        if hasattr(result, "to_dict"):

            try:

                data = result.to_dict()

                if isinstance(data, dict):

                    inner = data.get("res")

                    if isinstance(inner, dict):
                        return inner

                    return data

            except Exception as error:

                print(
                    "Warning: OCR "
                    "to_dict() failed:",
                    error,
                )

        # ----------------------------------------------------
        # Already dictionary
        # ----------------------------------------------------

        if isinstance(result, dict):

            inner = result.get("res")

            if isinstance(inner, dict):
                return inner

            return result

        print(
            "Warning: Unsupported OCR "
            "result type:",
            type(result),
        )

        return {}

    # ========================================================
    # CONVERT BOX
    # ========================================================

    def _convert_box(
        self,
        raw_box,
    ) -> Optional[Dict[str, int]]:

        if raw_box is None:
            return None

        try:

            if len(raw_box) < 4:
                return None

            return {
                "x1": int(raw_box[0]),
                "y1": int(raw_box[1]),
                "x2": int(raw_box[2]),
                "y2": int(raw_box[3]),
            }

        except (
            TypeError,
            ValueError,
            IndexError,
        ):
            return None

    # ========================================================
    # CONVERT POLYGON
    # ========================================================

    def _convert_polygon(
        self,
        polygon,
    ) -> List[List[int]]:

        converted: List[List[int]] = []

        if polygon is None:
            return converted

        try:

            for point in polygon:

                if point is None:
                    continue

                if len(point) < 2:
                    continue

                converted.append(
                    [
                        int(float(point[0])),
                        int(float(point[1])),
                    ]
                )

        except (
            TypeError,
            ValueError,
            IndexError,
        ):

            return []

        return converted

    # ========================================================
    # POLYGON -> BOX
    # ========================================================

    def _polygon_to_box(
        self,
        polygon,
    ) -> Optional[Dict[str, int]]:

        if not polygon:
            return None

        try:

            xs = [
                point[0]
                for point in polygon
                if len(point) >= 2
            ]

            ys = [
                point[1]
                for point in polygon
                if len(point) >= 2
            ]

            if not xs or not ys:
                return None

            return {
                "x1": int(min(xs)),
                "y1": int(min(ys)),
                "x2": int(max(xs)),
                "y2": int(max(ys)),
            }

        except Exception:
            return None

    # ========================================================
    # ORIENTATION
    # ========================================================

    def _detect_orientation(
        self,
        box: Dict[str, int],
        polygon,
        text: str,
    ) -> Tuple[str, float]:

        width = max(
            1,
            box["x2"] - box["x1"],
        )

        height = max(
            1,
            box["y2"] - box["y1"],
        )

        orientation = "horizontal"
        angle = 0.0

        # ----------------------------------------------------
        # Strong vertical box
        # ----------------------------------------------------

        if (
            height > width
            and height >= width * 1.15
        ):
            orientation = "vertical"

        # ----------------------------------------------------
        # Polygon angle
        # ----------------------------------------------------

        if (
            polygon
            and len(polygon) >= 2
        ):

            try:

                longest_dx = 0.0
                longest_dy = 0.0
                longest_length = -1.0

                for index in range(len(polygon)):

                    p1 = polygon[index]
                    p2 = polygon[
                        (index + 1) % len(polygon)
                    ]

                    if (
                        p1 is None
                        or p2 is None
                        or len(p1) < 2
                        or len(p2) < 2
                    ):
                        continue

                    dx = p2[0] - p1[0]
                    dy = p2[1] - p1[1]

                    length_squared = (
                        dx * dx
                        + dy * dy
                    )

                    if (
                        length_squared
                        > longest_length
                    ):
                        longest_length = (
                            length_squared
                        )
                        longest_dx = dx
                        longest_dy = dy

                if longest_length >= 0:

                    angle = math.degrees(
                        math.atan2(
                            longest_dy,
                            longest_dx,
                        )
                    )

                    # Normalize to [-90, 90).
                    while angle >= 90:
                        angle -= 180

                    while angle < -90:
                        angle += 180

                    if abs(angle) >= 55:
                        orientation = "vertical"
                    else:
                        # Keep the strong-box vertical result.
                        if not (
                            height >= width * 1.15
                        ):
                            orientation = "horizontal"

            except Exception:
                angle = 0.0

        # ----------------------------------------------------
        # Strong tall region safety
        # ----------------------------------------------------

        if height >= width * 1.35:
            orientation = "vertical"

        return (
            orientation,
            float(angle),
        )

    # ========================================================
    # REMOVE DUPLICATES
    # ========================================================

    def _remove_duplicates(
        self,
        detections: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:

        if not detections:
            return []

        # ----------------------------------------------------
        # Highest quality first.
        #
        # Script compatibility is included so that a Korean
        # result is not automatically discarded by Japanese OCR.
        # ----------------------------------------------------

        def quality(item):

            confidence = self._safe_float(
                item.get(
                    "confidence",
                    0.0,
                )
            )

            script_score = self._safe_float(
                item.get(
                    "script_score",
                    0.0,
                )
            )

            text_length = len(
                str(
                    item.get(
                        "text",
                        "",
                    )
                ).strip()
            )

            # Confidence remains the dominant factor.
            return (
                script_score * 0.35
                + confidence * 0.55
                + min(text_length, 100) / 10000.0
            )

        sorted_detections = sorted(
            detections,
            key=quality,
            reverse=True,
        )

        final: List[
            Dict[str, Any]
        ] = []

        for candidate in sorted_detections:

            candidate_box = candidate.get(
                "box"
            )

            if not isinstance(
                candidate_box,
                dict,
            ):
                continue

            duplicate_index = None

            for index, existing in enumerate(
                final
            ):

                existing_box = existing.get(
                    "box"
                )

                if not isinstance(
                    existing_box,
                    dict,
                ):
                    continue

                iou = self._calculate_iou(
                    candidate_box,
                    existing_box,
                )

                # Not the same physical region.
                if iou < 0.60:
                    continue

                # ------------------------------------------------
                # Same region:
                # Compare actual scripts.
                # ------------------------------------------------

                candidate_script = (
                    candidate.get(
                        "script",
                        "unknown",
                    )
                )

                existing_script = (
                    existing.get(
                        "script",
                        "unknown",
                    )
                )

                # If one is clearly Korean and the other clearly
                # Japanese, DO NOT blindly remove one.
                #
                # This protects Korean text from a false Japanese
                # OCR detection.
                if {
                    candidate_script,
                    existing_script,
                } == {
                    "korean",
                    "japanese",
                }:
                    continue

                # ------------------------------------------------
                # Same script / unknown script:
                # choose the better detection.
                # ------------------------------------------------

                duplicate_index = index
                break

            if duplicate_index is None:

                final.append(candidate)

            else:

                existing = final[
                    duplicate_index
                ]

                if quality(candidate) > quality(
                    existing
                ):
                    final[
                        duplicate_index
                    ] = candidate

        return final

    # ========================================================
    # SAFE FLOAT
    # ========================================================

    @staticmethod
    def _safe_float(value) -> float:

        try:
            value = float(value)

            if math.isnan(value):
                return 0.0

            if math.isinf(value):
                return 0.0

            return value

        except (
            TypeError,
            ValueError,
        ):
            return 0.0

    # ========================================================
    # IOU
    # ========================================================

    def _calculate_iou(
        self,
        box_a: Dict[str, int],
        box_b: Dict[str, int],
    ) -> float:

        try:

            ax1 = box_a["x1"]
            ay1 = box_a["y1"]
            ax2 = box_a["x2"]
            ay2 = box_a["y2"]

            bx1 = box_b["x1"]
            by1 = box_b["y1"]
            bx2 = box_b["x2"]
            by2 = box_b["y2"]

        except (
            KeyError,
            TypeError,
            ValueError,
        ):
            return 0.0

        # ----------------------------------------------------
        # Intersection
        # ----------------------------------------------------

        ix1 = max(
            ax1,
            bx1,
        )

        iy1 = max(
            ay1,
            by1,
        )

        ix2 = min(
            ax2,
            bx2,
        )

        iy2 = min(
            ay2,
            by2,
        )

        intersection_width = max(
            0,
            ix2 - ix1,
        )

        intersection_height = max(
            0,
            iy2 - iy1,
        )

        intersection = (
            intersection_width
            * intersection_height
        )

        # ----------------------------------------------------
        # Areas
        # ----------------------------------------------------

        area_a = (
            max(
                0,
                ax2 - ax1,
            )
            * max(
                0,
                ay2 - ay1,
            )
        )

        area_b = (
            max(
                0,
                bx2 - bx1,
            )
            * max(
                0,
                by2 - by1,
            )
        )

        union = (
            area_a
            + area_b
            - intersection
        )

        if union <= 0:
            return 0.0

        return (
            intersection
            / union
        )
