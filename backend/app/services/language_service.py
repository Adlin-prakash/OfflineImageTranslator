# ============================================================
# language_service.py
# ============================================================

import re


class LanguageService:

    KOREAN_PATTERN = re.compile(
        r"[\u1100-\u11FF"
        r"\u3130-\u318F"
        r"\uA960-\uA97F"
        r"\uAC00-\uD7AF"
        r"\uD7B0-\uD7FF]"
    )

    JAPANESE_PATTERN = re.compile(
        r"[\u3040-\u309F"
        r"\u30A0-\u30FF"
        r"\u31F0-\u31FF"
        r"\u4E00-\u9FFF]"
    )

    ENGLISH_PATTERN = re.compile(
        r"[A-Za-z]"
    )

    def detect_language(
        self,
        text: str,
    ) -> str:

        if not text:
            return "unknown"

        text = str(
            text
        ).strip()

        if not text:
            return "unknown"

        korean_chars = len(
            self.KOREAN_PATTERN.findall(
                text
            )
        )

        japanese_chars = len(
            self.JAPANESE_PATTERN.findall(
                text
            )
        )

        english_chars = len(
            self.ENGLISH_PATTERN.findall(
                text
            )
        )

        print()
        print(
            "Language detection:"
        )

        print(
            "Text:",
            repr(text),
        )

        print(
            "Korean:",
            korean_chars,
        )

        print(
            "Japanese:",
            japanese_chars,
        )

        print(
            "English:",
            english_chars,
        )

        # ----------------------------------------------------
        # Korean first
        # ----------------------------------------------------

        if korean_chars > 0:

            print(
                "Detected language: ko"
            )

            return "ko"

        # ----------------------------------------------------
        # Japanese
        # ----------------------------------------------------

        if japanese_chars > 0:

            print(
                "Detected language: ja"
            )

            return "ja"

        # ----------------------------------------------------
        # English
        # ----------------------------------------------------

        if english_chars > 0:

            print(
                "Detected language: en"
            )

            return "en"

        return "unknown"