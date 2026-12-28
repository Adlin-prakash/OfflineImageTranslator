from typing import Dict, List


class TextGroupingService:
    """
    Groups OCR detections while supporting both horizontal and vertical
    Japanese text.

    Horizontal:
        group lines by vertical proximity + horizontal overlap.

    Vertical:
        group lines/columns by horizontal proximity + vertical overlap.
    """

    def group_detections(self, detections: List[Dict]) -> List[Dict]:
        if not detections:
            return []

        # Keep horizontal and vertical detections separate.
        horizontal = [
            d for d in detections
            if d.get("orientation", "horizontal") != "vertical"
        ]

        vertical = [
            d for d in detections
            if d.get("orientation") == "vertical"
        ]

        groups: List[List[Dict]] = []

        # Horizontal text.
        for detection in sorted(
            horizontal,
            key=lambda item: (
                item["box"]["y1"],
                item["box"]["x1"],
            ),
        ):
            self._add_to_groups(groups, detection, vertical_mode=False)

        # Vertical text.
        vertical_groups: List[List[Dict]] = []

        for detection in sorted(
            vertical,
            key=lambda item: (
                item["box"]["x1"],
                item["box"]["y1"],
            ),
        ):
            self._add_to_groups(
                vertical_groups,
                detection,
                vertical_mode=True,
            )

        # Combine both kinds of groups.
        all_groups = groups + vertical_groups

        # Put groups in approximate reading order.
        all_groups.sort(
            key=lambda group: (
                min(item["box"]["y1"] for item in group),
                min(item["box"]["x1"] for item in group),
            )
        )

        return [
            self._create_group(group)
            for group in all_groups
        ]

    def _add_to_groups(
        self,
        groups: List[List[Dict]],
        detection: Dict,
        vertical_mode: bool,
    ):
        if groups:
            # Search all existing groups, not only the last group.
            # This prevents a vertical column from being incorrectly
            # attached to an unrelated neighboring line.
            for group in reversed(groups):
                if self._should_group(
                    group[-1],
                    detection,
                    vertical_mode=vertical_mode,
                ):
                    group.append(detection)
                    return

        groups.append([detection])

    def _should_group(
        self,
        previous: Dict,
        current: Dict,
        vertical_mode: bool = False,
    ) -> bool:
        if previous.get("language") != current.get("language"):
            return False

        if previous.get("orientation", "horizontal") != current.get(
            "orientation", "horizontal"
        ):
            return False

        a = previous["box"]
        b = current["box"]

        if vertical_mode:
            return self._should_group_vertical(a, b)
        return self._should_group_horizontal(a, b)

    def _should_group_horizontal(self, a: Dict, b: Dict) -> bool:
        a_height = max(1, a["y2"] - a["y1"])
        b_height = max(1, b["y2"] - b["y1"])

        min_height = min(a_height, b_height)
        max_height = max(a_height, b_height)

        if min_height / max_height < 0.55:
            return False

        vertical_gap = b["y1"] - a["y2"]

        if vertical_gap < -max_height * 0.35:
            return False

        if vertical_gap > min_height * 0.8:
            return False

        overlap = self._overlap_ratio(
            a["x1"], a["x2"],
            b["x1"], b["x2"],
        )

        return overlap >= 0.30

    def _should_group_vertical(self, a: Dict, b: Dict) -> bool:
        a_width = max(1, a["x2"] - a["x1"])
        b_width = max(1, b["x2"] - b["x1"])

        min_width = min(a_width, b_width)
        max_width = max(a_width, b_width)

        if min_width / max_width < 0.45:
            return False

        horizontal_gap = b["x1"] - a["x2"]

        # Adjacent vertical Japanese columns can be close together.
        # Reading order is right-to-left, but the final group is sorted
        # spatially later.
        if abs(horizontal_gap) > max_width * 2.5:
            return False

        overlap = self._overlap_ratio(
            a["y1"], a["y2"],
            b["y1"], b["y2"],
        )

        return overlap >= 0.30

    @staticmethod
    def _overlap_ratio(
        a1: int,
        a2: int,
        b1: int,
        b2: int,
    ) -> float:
        overlap = max(
            0,
            min(a2, b2) - max(a1, b1),
        )

        length = min(
            max(1, a2 - a1),
            max(1, b2 - b1),
        )

        return overlap / length

    def _create_group(self, group: List[Dict]) -> Dict:
        orientation = group[0].get(
            "orientation",
            "horizontal",
        )

        language = group[0]["language"]

        # Horizontal reading order: top -> bottom, left -> right.
        #
        # Vertical Japanese reading order is normally right -> left
        # between columns and top -> bottom inside a column.
        if orientation == "vertical":
            group = sorted(
                group,
                key=lambda item: (
                    -item["box"]["x1"],
                    item["box"]["y1"],
                ),
            )
        else:
            group = sorted(
                group,
                key=lambda item: (
                    item["box"]["y1"],
                    item["box"]["x1"],
                ),
            )

        texts = [
            item["text"]
            for item in group
        ]

        if language == "ja":
            combined_text = "".join(texts)
        else:
            combined_text = " ".join(
                text.strip()
                for text in texts
            )

        x1 = min(
            item["box"]["x1"]
            for item in group
        )
        y1 = min(
            item["box"]["y1"]
            for item in group
        )
        x2 = max(
            item["box"]["x2"]
            for item in group
        )
        y2 = max(
            item["box"]["y2"]
            for item in group
        )

        confidence = min(
            item["confidence"]
            for item in group
        )

        polygons = []

        for item in group:
            polygon = item.get("polygon")
            if polygon:
                polygons.append(polygon)

        return {
            "text": combined_text,
            "language": language,
            "confidence": confidence,
            "orientation": orientation,
            "angle": float(
                group[0].get("angle", 0.0)
            ),
            "box": {
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
            },
            "polygons": polygons,
            "source_detections": group,
        }
