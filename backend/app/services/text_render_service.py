# ============================================================
# text_render_service.py
# ============================================================

from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


class TextRenderService:
    """
    Render translated text onto the cleaned image.

    Supports:

        Horizontal Japanese
            ->
        Normal horizontal English

        Vertical Japanese
            ->
        English words placed vertically
        without breaking normal words unnecessarily.

    Important safety rules:

        - Never draw outside the OCR box.
        - Never draw outside the image.
        - Automatically reduce font size.
        - Preserve words when possible.
        - Split a word only when physically necessary.
        - Existing target-language text is not rendered again.
        - Failed translations are skipped.
    """

    # ========================================================
    # CONSTRUCTOR
    # ========================================================

    def __init__(self):

        print(
            "Loading text rendering service..."
        )

        # ----------------------------------------------------
        # Windows fonts
        # ----------------------------------------------------

        self.font_paths = [
            # Korean
            r"C:\Windows\Fonts\malgun.ttf",
            r"C:\Windows\Fonts\malgunsl.ttf",
            r"C:\Windows\Fonts\malgunbd.ttf",

            # Japanese
            r"C:\Windows\Fonts\msgothic.ttc",
            r"C:\Windows\Fonts\meiryo.ttc",
            r"C:\Windows\Fonts\YuGothM.ttc",

            # English
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\verdana.ttf",
            r"C:\Windows\Fonts\tahoma.ttf",

            # Japanese + English capable fonts
            r"C:\Windows\Fonts\msgothic.ttc",
            r"C:\Windows\Fonts\meiryo.ttc",
            r"C:\Windows\Fonts\YuGothM.ttc",

            # English fallback
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
            r"C:\Windows\Fonts\calibri.ttf",
            r"C:\Windows\Fonts\verdana.ttf",
            r"C:\Windows\Fonts\tahoma.ttf",
        ]

        self.font_path = self._find_font()

        if self.font_path:

            print(
                f"Using font: {self.font_path}"
            )

        else:

            print(
                "WARNING: No suitable font found."
            )

    # ========================================================
    # FIND FONT
    # ========================================================

    def _find_font(
        self,
    ) -> Optional[str]:

        for path in self.font_paths:

            if Path(path).exists():

                return path

        return None

    # ========================================================
    # GET FONT
    # ========================================================

    def _get_font(
        self,
        size: int,
    ):

        size = max(
            4,
            int(size),
        )

        if self.font_path:

            try:

                return ImageFont.truetype(
                    self.font_path,
                    size,
                )

            except Exception as exc:

                print(
                    "Font loading failed:",
                    repr(exc),
                )

        return ImageFont.load_default()

    # ========================================================
    # SAFE BOX
    # ========================================================

    def _safe_box(
        self,
        box: Dict,
        image_width: int,
        image_height: int,
    ) -> Optional[Dict]:

        if not isinstance(
            box,
            dict,
        ):
            return None

        try:

            x1 = int(
                round(
                    float(
                        box["x1"]
                    )
                )
            )

            y1 = int(
                round(
                    float(
                        box["y1"]
                    )
                )
            )

            x2 = int(
                round(
                    float(
                        box["x2"]
                    )
                )
            )

            y2 = int(
                round(
                    float(
                        box["y2"]
                    )
                )
            )

        except (
            KeyError,
            TypeError,
            ValueError,
        ):

            return None

        # ----------------------------------------------------
        # Clamp to image
        # ----------------------------------------------------

        x1 = max(
            0,
            min(
                x1,
                image_width - 1,
            ),
        )

        y1 = max(
            0,
            min(
                y1,
                image_height - 1,
            ),
        )

        x2 = max(
            0,
            min(
                x2,
                image_width,
            ),
        )

        y2 = max(
            0,
            min(
                y2,
                image_height,
            ),
        )

        if x2 <= x1:
            return None

        if y2 <= y1:
            return None

        return {
            "x1": x1,
            "y1": y1,
            "x2": x2,
            "y2": y2,
        }

    # ========================================================
    # BOX DIMENSIONS
    # ========================================================

    def _dimensions(
        self,
        box: Dict,
    ) -> Tuple[int, int, int, int, int, int]:

        x1 = int(
            box["x1"]
        )

        y1 = int(
            box["y1"]
        )

        x2 = int(
            box["x2"]
        )

        y2 = int(
            box["y2"]
        )

        width = max(
            1,
            x2 - x1,
        )

        height = max(
            1,
            y2 - y1,
        )

        return (
            x1,
            y1,
            x2,
            y2,
            width,
            height,
        )

    # ========================================================
    # TEXT SIZE
    # ========================================================

    def _text_size(
        self,
        draw,
        text: str,
        font,
        spacing: int = 4,
    ) -> Tuple[int, int]:

        if not text:
            return 0, 0

        bbox = draw.multiline_textbbox(
            (0, 0),
            text,
            font=font,
            spacing=spacing,
            align="center",
        )

        width = max(
            1,
            int(
                bbox[2] - bbox[0]
            ),
        )

        height = max(
            1,
            int(
                bbox[3] - bbox[1]
            ),
        )

        return (
            width,
            height,
        )

    # ========================================================
    # SINGLE LINE SIZE
    # ========================================================

    def _single_line_size(
        self,
        draw,
        text: str,
        font,
    ) -> Tuple[int, int]:

        if not text:
            return 0, 0

        bbox = draw.textbbox(
            (0, 0),
            text,
            font=font,
        )

        return (
            max(
                1,
                int(
                    bbox[2] - bbox[0]
                ),
            ),
            max(
                1,
                int(
                    bbox[3] - bbox[1]
                ),
            ),
        )

    # ========================================================
    # WORD WRAP
    # ========================================================

    def _wrap_horizontal(
        self,
        draw,
        text: str,
        font,
        max_width: int,
    ) -> str:

        text = (
            str(text)
            .replace(
                "\r\n",
                "\n",
            )
            .replace(
                "\r",
                "\n",
            )
            .strip()
        )

        if not text:
            return ""

        paragraphs = text.split(
            "\n"
        )

        lines = []

        for paragraph in paragraphs:

            paragraph = (
                paragraph.strip()
            )

            if not paragraph:
                continue

            words = paragraph.split()

            current = ""

            for word in words:

                candidate = (
                    word
                    if not current
                    else f"{current} {word}"
                )

                width, _ = (
                    self._single_line_size(
                        draw,
                        candidate,
                        font,
                    )
                )

                if width <= max_width:

                    current = candidate

                    continue

                if current:

                    lines.append(
                        current
                    )

                # ------------------------------------------------
                # Long word
                # ------------------------------------------------

                word_width, _ = (
                    self._single_line_size(
                        draw,
                        word,
                        font,
                    )
                )

                if word_width <= max_width:

                    current = word

                else:

                    chunks = (
                        self._split_long_word(
                            draw,
                            word,
                            font,
                            max_width,
                        )
                    )

                    if chunks:

                        lines.extend(
                            chunks[:-1]
                        )

                        current = (
                            chunks[-1]
                        )

                    else:

                        current = word

            if current:

                lines.append(
                    current
                )

        return "\n".join(
            lines
        )

    # ========================================================
    # SPLIT LONG WORD
    # ========================================================

    def _split_long_word(
        self,
        draw,
        word: str,
        font,
        max_width: int,
    ) -> List[str]:

        if not word:
            return []

        width, _ = (
            self._single_line_size(
                draw,
                word,
                font,
            )
        )

        if width <= max_width:

            return [
                word
            ]

        chunks = []

        current = ""

        for char in word:

            candidate = (
                current + char
            )

            candidate_width, _ = (
                self._single_line_size(
                    draw,
                    candidate,
                    font,
                )
            )

            if (
                current
                and candidate_width
                > max_width
            ):

                chunks.append(
                    current
                )

                current = char

            else:

                current = candidate

        if current:

            chunks.append(
                current
            )

        return chunks

    # ========================================================
    # VERTICAL WORDS
    # ========================================================

    def _vertical_words(
        self,
        text: str,
    ) -> List[str]:

        text = (
            str(text)
            .replace(
                "\r\n",
                "\n",
            )
            .replace(
                "\r",
                "\n",
            )
            .strip()
        )

        if not text:
            return []

        words = []

        for paragraph in text.split(
            "\n"
        ):

            paragraph = (
                paragraph.strip()
            )

            if not paragraph:
                continue

            parts = paragraph.split()

            words.extend(
                parts
            )

        return words

    # ========================================================
    # FIT HORIZONTAL
    # ========================================================

    def _fit_horizontal(
        self,
        draw,
        text: str,
        box: Dict,
    ) -> Optional[Dict]:

        (
            _x1,
            _y1,
            _x2,
            _y2,
            box_width,
            box_height,
        ) = self._dimensions(
            box
        )

        padding_x = max(
            5,
            int(
                box_width * 0.05
            ),
        )

        padding_y = max(
            4,
            int(
                box_height * 0.08
            ),
        )

        max_width = max(
            1,
            box_width
            - padding_x * 2,
        )

        max_height = max(
            1,
            box_height
            - padding_y * 2,
        )

        # Start according to box height.
        start = min(
            160,
            max(
                10,
                int(
                    box_height * 0.75
                ),
            ),
        )

        for size in range(
            start,
            3,
            -1,
        ):

            font = self._get_font(
                size
            )

            spacing = max(
                1,
                int(
                    size * 0.15
                ),
            )

            wrapped = (
                self._wrap_horizontal(
                    draw,
                    text,
                    font,
                    max_width,
                )
            )

            if not wrapped:
                continue

            text_width, text_height = (
                self._text_size(
                    draw,
                    wrapped,
                    font,
                    spacing,
                )
            )

            if (
                text_width <= max_width
                and
                text_height <= max_height
            ):

                return {
                    "text": wrapped,
                    "font": font,
                    "spacing": spacing,
                }

        # ----------------------------------------------------
        # Last resort
        # ----------------------------------------------------

        font = self._get_font(
            3
        )

        wrapped = (
            self._wrap_horizontal(
                draw,
                text,
                font,
                max_width,
            )
        )

        if not wrapped:
            return None

        return {
            "text": wrapped,
            "font": font,
            "spacing": 0,
        }

    # ========================================================
    # FIT VERTICAL
    # ========================================================

    def _fit_vertical(
        self,
        draw,
        text: str,
        box: Dict,
    ) -> Optional[Dict]:

        (
            _x1,
            _y1,
            _x2,
            _y2,
            box_width,
            box_height,
        ) = self._dimensions(
            box
        )

        padding_x = max(
            4,
            int(
                box_width * 0.10
            ),
        )

        padding_y = max(
            4,
            int(
                box_height * 0.025
            ),
        )

        max_width = max(
            1,
            box_width
            - padding_x * 2,
        )

        max_height = max(
            1,
            box_height
            - padding_y * 2,
        )

        words = (
            self._vertical_words(
                text
            )
        )

        if not words:
            return None

        # ----------------------------------------------------
        # IMPORTANT:
        #
        # We start small enough for narrow vertical columns.
        # ----------------------------------------------------

        start = min(
            72,
            max(
                8,
                int(
                    max_width * 0.85
                ),
            ),
        )

        # ----------------------------------------------------
        # First pass:
        #
        # Keep complete words.
        # ----------------------------------------------------

        for size in range(
            start,
            3,
            -1,
        ):

            font = self._get_font(
                size
            )

            spacing = max(
                1,
                int(
                    size * 0.18
                ),
            )

            valid = True

            for word in words:

                width, _ = (
                    self._single_line_size(
                        draw,
                        word,
                        font,
                    )
                )

                if width > max_width:

                    valid = False

                    break

            if not valid:
                continue

            rendered = "\n".join(
                words
            )

            text_width, text_height = (
                self._text_size(
                    draw,
                    rendered,
                    font,
                    spacing,
                )
            )

            if (
                text_width <= max_width
                and
                text_height <= max_height
            ):

                return {
                    "text": rendered,
                    "font": font,
                    "spacing": spacing,
                }

        # ----------------------------------------------------
        # Second pass:
        #
        # Split only words that physically cannot fit.
        # ----------------------------------------------------

        for size in range(
            min(
                48,
                max(
                    8,
                    int(
                        max_width * 0.75
                    ),
                ),
            ),
            2,
            -1,
        ):

            font = self._get_font(
                size
            )

            spacing = max(
                1,
                int(
                    size * 0.12
                ),
            )

            safe_words = []

            for word in words:

                width, _ = (
                    self._single_line_size(
                        draw,
                        word,
                        font,
                    )
                )

                if width <= max_width:

                    safe_words.append(
                        word
                    )

                else:

                    safe_words.extend(
                        self._split_long_word(
                            draw,
                            word,
                            font,
                            max_width,
                        )
                    )

            if not safe_words:
                continue

            rendered = "\n".join(
                safe_words
            )

            text_width, text_height = (
                self._text_size(
                    draw,
                    rendered,
                    font,
                    spacing,
                )
            )

            if (
                text_width <= max_width
                and
                text_height <= max_height
            ):

                return {
                    "text": rendered,
                    "font": font,
                    "spacing": spacing,
                }

        # ----------------------------------------------------
        # Last resort
        # ----------------------------------------------------

        font = self._get_font(
            3
        )

        safe_words = []

        for word in words:

            safe_words.extend(
                self._split_long_word(
                    draw,
                    word,
                    font,
                    max_width,
                )
            )

        if not safe_words:
            return None

        return {
            "text": "\n".join(
                safe_words
            ),
            "font": font,
            "spacing": 0,
        }

    # ========================================================
    # DRAW TEXT
    # ========================================================

    def _draw_text_inside_box(
        self,
        image: Image.Image,
        text: str,
        font,
        spacing: int,
        box: Dict,
    ) -> bool:

        if not text:
            return False

        (
            x1,
            y1,
            x2,
            y2,
            width,
            height,
        ) = self._dimensions(
            box
        )

        margin_x = max(
            2,
            int(
                width * 0.04
            ),
        )

        margin_y = max(
            2,
            int(
                height * 0.03
            ),
        )

        available_width = max(
            1,
            width
            - margin_x * 2,
        )

        available_height = max(
            1,
            height
            - margin_y * 2,
        )

        # ----------------------------------------------------
        # Measure text
        # ----------------------------------------------------

        dummy = Image.new(
            "RGBA",
            (
                10,
                10,
            ),
            (
                0,
                0,
                0,
                0,
            ),
        )

        dummy_draw = ImageDraw.Draw(
            dummy
        )

        bbox = (
            dummy_draw.multiline_textbbox(
                (0, 0),
                text,
                font=font,
                spacing=spacing,
                align="center",
            )
        )

        raw_width = max(
            1,
            int(
                bbox[2] - bbox[0]
            ),
        )

        raw_height = max(
            1,
            int(
                bbox[3] - bbox[1]
            ),
        )

        # ----------------------------------------------------
        # Render complete text
        # ----------------------------------------------------

        layer = Image.new(
            "RGBA",
            (
                raw_width + 12,
                raw_height + 12,
            ),
            (
                0,
                0,
                0,
                0,
            ),
        )

        layer_draw = ImageDraw.Draw(
            layer
        )

        tx = 6 - bbox[0]
        ty = 6 - bbox[1]

        layer_draw.multiline_text(
            (
                int(tx),
                int(ty),
            ),
            text,
            font=font,
            fill=(
                0,
                0,
                0,
                255,
            ),
            spacing=spacing,
            align="center",
        )

        # ----------------------------------------------------
        # Scale complete text to fit.
        # ----------------------------------------------------

        scale = min(
            1.0,
            available_width
            / max(
                1,
                layer.width,
            ),
            available_height
            / max(
                1,
                layer.height,
            ),
        )

        if scale < 1.0:

            new_width = max(
                1,
                int(
                    layer.width
                    * scale
                ),
            )

            new_height = max(
                1,
                int(
                    layer.height
                    * scale
                ),
            )

            layer = layer.resize(
                (
                    new_width,
                    new_height,
                ),
                Image.Resampling.LANCZOS,
            )

        # ----------------------------------------------------
        # Final position
        # ----------------------------------------------------

        paste_x = (
            x1
            + (
                width
                - layer.width
            )
            // 2
        )

        paste_y = (
            y1
            + (
                height
                - layer.height
            )
            // 2
        )

        # ----------------------------------------------------
        # HARD CLAMP
        # ----------------------------------------------------

        paste_x = max(
            x1 + margin_x,
            paste_x,
        )

        paste_y = max(
            y1 + margin_y,
            paste_y,
        )

        paste_x = min(
            paste_x,
            x2
            - margin_x
            - layer.width,
        )

        paste_y = min(
            paste_y,
            y2
            - margin_y
            - layer.height,
        )

        # ----------------------------------------------------
        # Safety crop.
        #
        # Even if something unexpected happens, text cannot
        # escape the OCR box.
        # ----------------------------------------------------

        left = max(
            0,
            x1 - paste_x,
        )

        top = max(
            0,
            y1 - paste_y,
        )

        right = min(
            layer.width,
            x2 - paste_x,
        )

        bottom = min(
            layer.height,
            y2 - paste_y,
        )

        if right <= left:
            return False

        if bottom <= top:
            return False

        if (
            left != 0
            or top != 0
            or right != layer.width
            or bottom != layer.height
        ):

            layer = layer.crop(
                (
                    left,
                    top,
                    right,
                    bottom,
                )
            )

            paste_x += left
            paste_y += top

        # ----------------------------------------------------
        # Paste
        # ----------------------------------------------------

        image.paste(
            layer,
            (
                int(paste_x),
                int(paste_y),
            ),
            layer,
        )

        return True

    # ========================================================
    # ORIENTATION
    # ========================================================

    def _get_orientation(
        self,
        item: Dict,
    ) -> str:

        # ----------------------------------------------------
        # Trust OCR orientation first.
        # ----------------------------------------------------

        explicit = item.get(
            "orientation"
        )

        if explicit is not None:

            value = str(
                explicit
            ).strip().lower()

            if value in {
                "vertical",
                "horizontal",
            }:

                return value

        # ----------------------------------------------------
        # Fallback to geometry.
        # ----------------------------------------------------

        box = item.get(
            "box"
        )

        if not isinstance(
            box,
            dict,
        ):

            return "horizontal"

        try:

            width = (
                float(
                    box["x2"]
                )
                -
                float(
                    box["x1"]
                )
            )

            height = (
                float(
                    box["y2"]
                )
                -
                float(
                    box["y1"]
                )
            )

        except (
            KeyError,
            TypeError,
            ValueError,
        ):

            return "horizontal"

        if width <= 0 or height <= 0:

            return "horizontal"

        # Strong vertical region.

        if (
            height >= width * 1.35
        ):

            return "vertical"

        return "horizontal"

    # ========================================================
    # RENDER ONE
    # ========================================================

    def _render_item(
        self,
        image: Image.Image,
        item: Dict,
    ) -> bool:

        if not isinstance(
            item,
            dict,
        ):

            return False

        language = str(
            item.get(
                "language",
                "",
            )
        ).strip().lower()

        # ----------------------------------------------------
        # Existing target language
        # ----------------------------------------------------

        if language == "en":

            return True

        # ----------------------------------------------------
        # Only render successful translations.
        # ----------------------------------------------------

        translation_success = item.get(
            "translation_success",
            True,
        )

        if (
            translation_success
            is False
        ):

            print(
                "Skipping failed translation:"
                f" {item.get('text')!r}"
            )

            return False

        translation = item.get(
            "translation"
        )

        if translation is None:

            return False

        translation = str(
            translation
        ).strip()

        if not translation:

            return False

        # ----------------------------------------------------
        # Box
        # ----------------------------------------------------

        box = item.get(
            "box"
        )

        if not isinstance(
            box,
            dict,
        ):

            return False

        safe_box = self._safe_box(
            box,
            image.width,
            image.height,
        )

        if safe_box is None:

            return False

        orientation = (
            self._get_orientation(
                item
            )
        )

        draw = ImageDraw.Draw(
            image
        )

        # ----------------------------------------------------
        # Vertical
        # ----------------------------------------------------

        if orientation == "vertical":

            layout = (
                self._fit_vertical(
                    draw,
                    translation,
                    safe_box,
                )
            )

        # ----------------------------------------------------
        # Horizontal
        # ----------------------------------------------------

        else:

            layout = (
                self._fit_horizontal(
                    draw,
                    translation,
                    safe_box,
                )
            )

        if not layout:

            return False

        text = layout.get(
            "text"
        )

        font = layout.get(
            "font"
        )

        spacing = layout.get(
            "spacing",
            0,
        )

        if not text or font is None:

            return False

        print(
            "Rendering:",
            repr(translation),
            "| orientation:",
            orientation,
            "| box:",
            safe_box,
        )

        return self._draw_text_inside_box(
            image,
            text,
            font,
            spacing,
            safe_box,
        )

    # ========================================================
    # MAIN
    # ========================================================

    def render_translations(
        self,
        image_path: str,
        translations: List[Dict],
        output_path: str,
    ):

        print(
            "\nRendering translations..."
        )

        image = Image.open(
            image_path
        ).convert(
            "RGB"
        )

        print(
            f"Image size: "
            f"{image.width}x{image.height}"
        )

        if not isinstance(
            translations,
            list,
        ):

            translations = []

        rendered = 0
        failed = 0

        # ----------------------------------------------------
        # Render each translation
        # ----------------------------------------------------

        for index, item in enumerate(
            translations
        ):

            try:

                success = (
                    self._render_item(
                        image,
                        item,
                    )
                )

                if success:

                    rendered += 1

                    print(
                        f"Rendered translation "
                        f"[{index}]"
                    )

                else:

                    failed += 1

                    print(
                        f"Failed translation "
                        f"render [{index}]"
                    )

            except Exception as exc:

                failed += 1

                print(
                    f"Render error "
                    f"[{index}]:",
                    repr(exc),
                )

        # ----------------------------------------------------
        # Save
        # ----------------------------------------------------

        output_file = Path(
            output_path
        )

        output_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        image.save(
            output_file,
            format="PNG",
        )

        print(
            f"Translated image saved: "
            f"{output_file}"
        )

        print(
            f"Render result: "
            f"{rendered} rendered, "
            f"{failed} failed"
        )

        return output_file