# ============================================================
# translator.py
# ============================================================

from pathlib import Path

import cv2
import numpy as np

from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    UploadFile,
)

from app.services.image_service import ImageService
from app.services.image_edit_service import ImageEditService
from app.services.language_service import LanguageService
from app.services.ocr_service import OCRService
from app.services.text_grouping_service import TextGroupingService
from app.services.translation_service import TranslationService
from app.services.text_render_service import TextRenderService


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/api",
    tags=[
        "translator"
    ],
)


# ============================================================
# SERVICES
# ============================================================

image_service = ImageService()

ocr_service = OCRService()

language_service = LanguageService()

text_grouping_service = (
    TextGroupingService()
)

translation_service = (
    TranslationService()
)

image_edit_service = (
    ImageEditService()
)

text_render_service = (
    TextRenderService()
)


# ============================================================
# LANGUAGE DETECTION
# ============================================================

def detect_languages(
    detections,
):

    if detections is None:

        return []

    for detection in detections:

        if not isinstance(
            detection,
            dict,
        ):

            continue

        text = detection.get(
            "text",
            "",
        )

        if not text:

            detection[
                "language"
            ] = "unknown"

            continue

        try:

            language = (
                language_service
                .detect_language(
                    text
                )
            )

            if not language:

                language = (
                    "unknown"
                )

            detection[
                "language"
            ] = str(
                language
            ).lower().strip()

        except Exception as exc:

            print(
                "Language detection failed:",
                repr(exc),
            )

            detection[
                "language"
            ] = "unknown"

    return detections


# ============================================================
# TRANSLATION VALIDATION
# ============================================================

def is_valid_translation(
    original_text,
    translated_text,
):

    # --------------------------------------------------------
    # Original text
    # --------------------------------------------------------

    if original_text is None:

        return False

    original_text = str(
        original_text
    ).strip()

    if not original_text:

        return False

    # --------------------------------------------------------
    # Translation
    # --------------------------------------------------------

    if translated_text is None:

        return False

    if isinstance(
        translated_text,
        bytes,
    ):

        try:

            translated_text = (
                translated_text.decode(
                    "utf-8",
                    errors="ignore",
                )
            )

        except Exception:

            return False

    if not isinstance(
        translated_text,
        str,
    ):

        return False

    translated_text = (
        translated_text.strip()
    )

    if not translated_text:

        return False

    if translated_text.lower() in {
        "none",
        "null",
        "nan",
        "n/a",
    }:

        return False

    return True


# ============================================================
# TRANSLATE GROUPS
# ============================================================

def translate_groups(
    groups,
    target_language: str,
):

    translations = []

    if groups is None:

        groups = []

    for group in groups:

        if not isinstance(
            group,
            dict,
        ):

            continue

        text = group.get(
            "text",
            "",
        )

        language = group.get(
            "language",
            "unknown",
        )

        text = (
            str(text).strip()
            if text is not None
            else ""
        )

        language = (
            str(language)
            .strip()
            .lower()
            if language is not None
            else "unknown"
        )

        translation = None

        translation_success = False

        # ----------------------------------------------------
        # Same language
        # ----------------------------------------------------

        if (
            text
            and
            language
            == target_language
        ):

            translation = text

            translation_success = True

        # ----------------------------------------------------
        # Unknown language
        # ----------------------------------------------------

        elif (
            text
            and
            language != "unknown"
        ):

            try:

                result = (
                    translation_service
                    .translate(
                        text=text,
                        source_language=language,
                        target_language=target_language,
                    )
                )

                if is_valid_translation(
                    text,
                    result,
                ):

                    translation = str(
                        result
                    ).strip()

                    translation_success = (
                        True
                    )

            except Exception as exc:

                print(
                    "\nTranslation failed:"
                )

                print(
                    "Text:",
                    repr(text),
                )

                print(
                    "Language:",
                    language,
                )

                print(
                    "Error:",
                    repr(exc),
                )

                translation = None

                translation_success = (
                    False
                )

        # ----------------------------------------------------
        # Store result
        # ----------------------------------------------------

        translations.append(
            {
                "text": text,

                "language": language,

                "translation": translation,

                "translation_success":
                    translation_success,

                "confidence": group.get(
                    "confidence",
                    0.0,
                ),

                "orientation": group.get(
                    "orientation",
                    "horizontal",
                ),

                "angle": group.get(
                    "angle",
                    0.0,
                ),

                "box": group.get(
                    "box",
                    {},
                ),

                "polygons": group.get(
                    "polygons",
                    [],
                ),

                "source_detections":
                    group.get(
                        "source_detections",
                        [],
                    ),
            }
        )

    return translations


# ============================================================
# SAFE REPLACEMENTS
# ============================================================

def get_safe_replacements(
    translations,
    target_language,
):

    safe = []

    if translations is None:

        return safe

    for item in translations:

        if not isinstance(
            item,
            dict,
        ):

            continue

        text = item.get(
            "text",
            "",
        )

        language = item.get(
            "language",
            "unknown",
        )

        translation = item.get(
            "translation"
        )

        success = item.get(
            "translation_success",
            False,
        )

        # ----------------------------------------------------
        # Text required
        # ----------------------------------------------------

        if not text:

            continue

        # ----------------------------------------------------
        # Must have successful translation
        # ----------------------------------------------------

        if success is not True:

            continue

        # ----------------------------------------------------
        # Translation required
        # ----------------------------------------------------

        if not translation:

            continue

        # ----------------------------------------------------
        # Don't remove existing target text
        # ----------------------------------------------------

        if (
            str(language)
            .lower()
            .strip()
            ==
            target_language
        ):

            continue

        # ----------------------------------------------------
        # Box required
        # ----------------------------------------------------

        box = item.get(
            "box"
        )

        if not isinstance(
            box,
            dict,
        ):

            continue

        required = (
            "x1",
            "y1",
            "x2",
            "y2",
        )

        if not all(
            key in box
            for key in required
        ):

            continue

        # ----------------------------------------------------
        # Keep orientation.
        #
        # This is important for vertical Japanese.
        # ----------------------------------------------------

        if (
            "orientation"
            not in item
        ):

            item[
                "orientation"
            ] = "horizontal"

        safe.append(
            item
        )

    return safe


# ============================================================
# OCR + TRANSLATION
# ============================================================

@router.post(
    "/translate-image"
)
async def translate_image(
    image: UploadFile = File(...),
    target_language: str = Form("en"),
):

    try:

        # ----------------------------------------------------
        # Validate image
        # ----------------------------------------------------

        if not image.content_type:

            raise ValueError(
                "Unable to determine image type."
            )

        if not image.content_type.startswith(
            "image/"
        ):

            raise ValueError(
                "Uploaded file must be an image."
            )

        target_language = (
            target_language
            .strip()
            .lower()
            if target_language
            else "en"
        )

        if not target_language:

            target_language = "en"

        # ----------------------------------------------------
        # Save
        # ----------------------------------------------------

        file_path = (
            await image_service
            .save_uploaded_image(
                image
            )
        )

        # ----------------------------------------------------
        # OCR
        # ----------------------------------------------------

        detections = (
            ocr_service
            .extract_text(
                str(file_path)
            )
        )

        if detections is None:

            detections = []

        # ----------------------------------------------------
        # Language
        # ----------------------------------------------------

        detections = (
            detect_languages(
                detections
            )
        )

        # ----------------------------------------------------
        # Group
        # ----------------------------------------------------

        groups = (
            text_grouping_service
            .group_detections(
                detections
            )
        )

        if groups is None:

            groups = []

        # ----------------------------------------------------
        # Translate
        # ----------------------------------------------------

        translations = (
            translate_groups(
                groups,
                target_language,
            )
        )

        # ----------------------------------------------------
        # Response
        # ----------------------------------------------------

        return {

            "success": True,

            "message":
                "Image translated successfully",

            "filename":
                file_path.name,

            "target_language":
                target_language,

            "detected_text_count":
                len(detections),

            "translation_group_count":
                len(translations),

            "translations":
                translations,
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:

        print(
            "translate-image error:",
            repr(error),
        )

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ============================================================
# REMOVE TEXT
# ============================================================

@router.post(
    "/remove-text"
)
async def remove_text(
    image: UploadFile = File(...),
):

    try:

        if not image.content_type:

            raise ValueError(
                "Unable to determine image type."
            )

        if not image.content_type.startswith(
            "image/"
        ):

            raise ValueError(
                "Uploaded file must be an image."
            )

        # ----------------------------------------------------
        # Save
        # ----------------------------------------------------

        file_path = (
            await image_service
            .save_uploaded_image(
                image
            )
        )

        # ----------------------------------------------------
        # OCR
        # ----------------------------------------------------

        detections = (
            ocr_service
            .extract_text(
                str(file_path)
            )
        )

        if detections is None:

            detections = []

        # ----------------------------------------------------
        # Language
        # ----------------------------------------------------

        detections = (
            detect_languages(
                detections
            )
        )

        # ----------------------------------------------------
        # Group
        # ----------------------------------------------------

        groups = (
            text_grouping_service
            .group_detections(
                detections
            )
        )

        if groups is None:

            groups = []

        # ----------------------------------------------------
        # Remove only non-English
        # ----------------------------------------------------

        removable = []

        for group in groups:

            language = str(
                group.get(
                    "language",
                    "unknown",
                )
            ).lower().strip()

            if language != "en":

                removable.append(
                    group
                )

        # ----------------------------------------------------
        # Create mask
        # ----------------------------------------------------

        image_array, mask = (
            image_edit_service
            .create_mask(
                str(file_path),
                removable,
            )
        )

        # ----------------------------------------------------
        # Inpaint
        # ----------------------------------------------------

        clean_image = (
            image_edit_service
            .inpaint(
                image_array,
                mask,
            )
        )

        # ----------------------------------------------------
        # Output
        # ----------------------------------------------------

        output_path = (
            f"outputs/clean_{file_path.name}"
        )

        image_edit_service.save_image(
            clean_image,
            output_path,
        )

        return {

            "success": True,

            "message":
                "Original text removed",

            "filename":
                file_path.name,

            "output_file":
                output_path,

            "group_count":
                len(removable),
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:

        print(
            "remove-text error:",
            repr(error),
        )

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ============================================================
# COMPLETE TRANSLATION
# ============================================================

@router.post(
    "/translate-image-final"
)
async def translate_image_final(
    image: UploadFile = File(...),
    target_language: str = Form("en"),
):

    try:

        # ====================================================
        # 1. VALIDATE IMAGE
        # ====================================================

        if not image.content_type:

            raise ValueError(
                "Unable to determine image type."
            )

        if not image.content_type.startswith(
            "image/"
        ):

            raise ValueError(
                "Uploaded file must be an image."
            )

        # ====================================================
        # 2. TARGET LANGUAGE
        # ====================================================

        target_language = (
            target_language
            .strip()
            .lower()
            if target_language
            else "en"
        )

        if not target_language:

            target_language = "en"

        # ====================================================
        # 3. SAVE ORIGINAL
        # ====================================================

        file_path = (
            await image_service
            .save_uploaded_image(
                image
            )
        )

        print(
            "\n======================================"
        )

        print(
            "IMAGE TRANSLATION STARTED"
        )

        print(
            "======================================"
        )

        print(
            "Input:",
            file_path,
        )

        print(
            "Target:",
            target_language,
        )

        # ====================================================
        # 4. OCR
        # ====================================================

        detections = (
            ocr_service
            .extract_text(
                str(file_path)
            )
        )

        if detections is None:

            detections = []

        print(
            "OCR detections:",
            len(detections),
        )

        # ====================================================
        # 5. LANGUAGE DETECTION
        # ====================================================

        detections = (
            detect_languages(
                detections
            )
        )

        # ====================================================
        # 6. GROUPING
        # ====================================================

        groups = (
            text_grouping_service
            .group_detections(
                detections
            )
        )

        if groups is None:

            groups = []

        print(
            "Translation groups:",
            len(groups),
        )

        # ====================================================
        # 7. TRANSLATION
        # ====================================================

        translations = (
            translate_groups(
                groups,
                target_language,
            )
        )

        # ====================================================
        # 8. SAFE REPLACEMENTS
        # ====================================================

        safe_replacements = (
            get_safe_replacements(
                translations,
                target_language,
            )
        )

        print(
            "Safe replacements:",
            len(
                safe_replacements
            ),
        )

        # ----------------------------------------------------
        # Debug every replacement
        # ----------------------------------------------------

        for index, item in enumerate(
            safe_replacements
        ):

            print(
                "\nReplacement",
                index + 1,
            )

            print(
                "Original:",
                repr(
                    item.get(
                        "text"
                    )
                ),
            )

            print(
                "Translation:",
                repr(
                    item.get(
                        "translation"
                    )
                ),
            )

            print(
                "Language:",
                item.get(
                    "language"
                ),
            )

            print(
                "Orientation:",
                item.get(
                    "orientation"
                ),
            )

            print(
                "Box:",
                item.get(
                    "box"
                ),
            )

        # ====================================================
        # 9. READ IMAGE
        # ====================================================

        image_array = cv2.imread(
            str(file_path)
        )

        if image_array is None:

            raise ValueError(
                "Unable to read uploaded image."
            )

        # ====================================================
        # 10. MASK
        # ====================================================

        if safe_replacements:

            image_array, mask = (
                image_edit_service
                .create_mask(
                    str(file_path),
                    safe_replacements,
                )
            )

        else:

            mask = np.zeros(
                image_array.shape[:2],
                dtype=np.uint8,
            )

        # ====================================================
        # 11. INPAINT
        # ====================================================

        if safe_replacements:

            clean_image = (
                image_edit_service
                .inpaint(
                    image_array,
                    mask,
                )
            )

        else:

            clean_image = image_array

        # ====================================================
        # 12. SAVE CLEAN IMAGE
        # ====================================================

        clean_path = (
            f"outputs/"
            f"clean_{file_path.name}"
        )

        image_edit_service.save_image(
            clean_image,
            clean_path,
        )

        print(
            "Clean image:",
            clean_path,
        )

        # ====================================================
        # 13. RENDER
        # ====================================================

        final_path = (
            f"outputs/"
            f"translated_{file_path.name}"
        )

        if safe_replacements:

            rendered_path = (
                text_render_service
                .render_translations(
                    clean_path,
                    safe_replacements,
                    final_path,
                )
            )

        else:

            # ------------------------------------------------
            # No translations.
            # Preserve clean/original image.
            # ------------------------------------------------

            Path(
                final_path
            ).parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            cv2.imwrite(
                final_path,
                clean_image,
            )

            rendered_path = Path(
                final_path
            )

        # ====================================================
        # 14. FINAL RESPONSE
        # ====================================================

        response_translations = []

        for item in translations:

            response_translations.append(
                {
                    "text":
                        item.get(
                            "text",
                            "",
                        ),

                    "language":
                        item.get(
                            "language",
                            "unknown",
                        ),

                    "translation":
                        item.get(
                            "translation"
                        ),

                    "confidence":
                        item.get(
                            "confidence",
                            0.0,
                        ),

                    "box":
                        item.get(
                            "box",
                            {},
                        ),

                    "polygons":
                        item.get(
                            "polygons",
                            [],
                        ),
                }
            )

        print(
            "\n======================================"
        )

        print(
            "IMAGE TRANSLATION COMPLETE"
        )

        print(
            "Final:",
            rendered_path,
        )

        print(
            "======================================\n"
        )

        return {

            "success": True,

            "message":
                "Image translated successfully",

            "filename":
                file_path.name,

            "target_language":
                target_language,

            "detected_text_count":
                len(detections),

            "translation_group_count":
                len(translations),

            "output_file":
                str(rendered_path),

            "image_url":
                f"/{str(rendered_path).replace(chr(92), '/')}",

            "translations":
                response_translations,
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except Exception as error:

        print(
            "\n======================================"
        )

        print(
            "FINAL TRANSLATION ERROR"
        )

        print(
            repr(error)
        )

        print(
            "======================================\n"
        )

        raise HTTPException(
            status_code=500,
            detail=str(error),
        )