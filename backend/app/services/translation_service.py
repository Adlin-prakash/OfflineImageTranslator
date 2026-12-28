# ============================================================
# translation_service.py
# ============================================================

import argostranslate.translate


class TranslationService:
    """
    Offline translation service using Argos Translate.

    Supported examples:

        ja -> en
        ko -> en
        en -> ja
        en -> ko

    The actual language pairs depend on the installed
    Argos Translate packages.
    """

    # ========================================================
    # CONSTRUCTOR
    # ========================================================

    def __init__(self):

        print(
            "\n======================================"
        )

        print(
            "Loading offline translation engine..."
        )

        print(
            "======================================"
        )

        self.languages = (
            argostranslate
            .translate
            .get_installed_languages()
        )

        print(
            "\nInstalled translation languages:"
        )

        if not self.languages:

            print(
                "WARNING: No Argos languages installed."
            )

        for language in self.languages:

            print(
                f"- {language.code}: "
                f"{language.name}"
            )

        print(
            "\nOffline translation engine ready."
        )

    # ========================================================
    # FIND LANGUAGE
    # ========================================================

    def _find_language(
        self,
        language_code: str,
    ):

        language_code = (
            str(
                language_code
            )
            .strip()
            .lower()
        )

        for language in self.languages:

            if (
                language.code
                == language_code
            ):

                return language

        return None

    # ========================================================
    # TRANSLATE
    # ========================================================

    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> str:

        # ----------------------------------------------------
        # Validate text
        # ----------------------------------------------------

        if text is None:

            return ""

        text = str(
            text
        ).strip()

        if not text:

            return ""

        # ----------------------------------------------------
        # Normalize language codes
        # ----------------------------------------------------

        source_language = (
            str(
                source_language
            )
            .strip()
            .lower()
        )

        target_language = (
            str(
                target_language
            )
            .strip()
            .lower()
        )

        print(
            "\n--------------------------------------"
        )

        print(
            "Translation request"
        )

        print(
            "Source:",
            source_language,
        )

        print(
            "Target:",
            target_language,
        )

        print(
            "Text:",
            repr(text),
        )

        # ----------------------------------------------------
        # Same language
        # ----------------------------------------------------

        if (
            source_language
            == target_language
        ):

            return text

        # ----------------------------------------------------
        # Check source language
        # ----------------------------------------------------

        source = self._find_language(
            source_language
        )

        if source is None:

            raise RuntimeError(
                "Argos source language "
                f"'{source_language}' "
                "is not installed."
            )

        # ----------------------------------------------------
        # Check target language
        # ----------------------------------------------------

        target = self._find_language(
            target_language
        )

        if target is None:

            raise RuntimeError(
                "Argos target language "
                f"'{target_language}' "
                "is not installed."
            )

        # ----------------------------------------------------
        # Find translation package
        # ----------------------------------------------------

        try:

            package = source.get_translation(
                target
            )

        except Exception as error:

            raise RuntimeError(
                "No Argos translation model "
                f"available for "
                f"{source_language} -> "
                f"{target_language}. "
                f"Original error: {error}"
            ) from error

        if package is None:

            raise RuntimeError(
                "No Argos translation model "
                f"available for "
                f"{source_language} -> "
                f"{target_language}."
            )

        # ----------------------------------------------------
        # Translate
        # ----------------------------------------------------

        try:

            result = package.translate(
                text
            )

        except Exception as error:

            raise RuntimeError(
                "Argos translation failed for "
                f"{source_language} -> "
                f"{target_language}: "
                f"{error}"
            ) from error

        # ----------------------------------------------------
        # Validate result
        # ----------------------------------------------------

        if result is None:

            return ""

        result = str(
            result
        ).strip()

        print(
            "Translation result:",
            repr(result),
        )

        return result