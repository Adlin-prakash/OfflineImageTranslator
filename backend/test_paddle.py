import os

# ============================================================
# PaddlePaddle / PaddleOCR CPU compatibility settings
# ============================================================

# Disable MKL-DNN / oneDNN
os.environ["FLAGS_use_mkldnn"] = "0"

# Disable oneDNN
os.environ["FLAGS_use_onednn"] = "0"

# IMPORTANT:
# Disable PIR because some PaddleX/PaddleOCR CPU
# combinations can trigger the following error:
#
# ConvertPirAttribute2RuntimeAttribute not support
# [pir::ArrayAttribute<pir::DoubleAttribute>]
#
os.environ["FLAGS_enable_pir_api"] = "0"


# ============================================================
# Import PaddleOCR AFTER setting environment variables
# ============================================================

from paddleocr import PaddleOCR


# ============================================================
# Configuration
# ============================================================

IMAGE_PATH = (
    r"uploads\ChatGPT Image Aug 24, 2026, 12_20_07 AM.png"
)


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 60)
    print("PaddleOCR CPU Test")
    print("=" * 60)

    print()
    print("Environment:")
    print(
        "FLAGS_use_mkldnn =",
        os.environ.get(
            "FLAGS_use_mkldnn"
        ),
    )

    print(
        "FLAGS_use_onednn =",
        os.environ.get(
            "FLAGS_use_onednn"
        ),
    )

    print(
        "FLAGS_enable_pir_api =",
        os.environ.get(
            "FLAGS_enable_pir_api"
        ),
    )

    print()
    print("Creating OCR model...")

    # ========================================================
    # Create OCR model
    # ========================================================

    ocr = PaddleOCR(

        # Japanese OCR
        lang="japan",

        # We don't need document orientation
        # for this project yet.
        use_doc_orientation_classify=False,

        # We don't need document unwarping.
        use_doc_unwarping=False,

        # We don't need text-line orientation.
        use_textline_orientation=False,

        # Explicitly disable MKL-DNN / oneDNN.
        enable_mkldnn=False,
    )

    print()
    print("OCR model created successfully.")

    # ========================================================
    # Check image
    # ========================================================

    print()
    print("Image:")
    print(IMAGE_PATH)

    if not os.path.exists(
        IMAGE_PATH
    ):

        print()
        print("ERROR:")
        print(
            "Image does not exist:"
        )
        print(IMAGE_PATH)

        return

    print(
        "Image found successfully."
    )

    # ========================================================
    # Run OCR
    # ========================================================

    print()
    print("Running OCR...")
    print()

    try:

        result = ocr.predict(
            IMAGE_PATH
        )

    except Exception as error:

        print()
        print("=" * 60)
        print("OCR FAILED")
        print("=" * 60)

        print()
        print(
            "Exception type:"
        )

        print(
            type(error).__name__
        )

        print()
        print(
            "Exception:"
        )

        print(error)

        print()
        print("=" * 60)

        return

    # ========================================================
    # Success
    # ========================================================

    print()
    print("=" * 60)
    print("OCR SUCCESS!")
    print("=" * 60)

    # ========================================================
    # Print result
    # ========================================================

    for index, item in enumerate(
        result
    ):

        print()
        print(
            f"Result #{index + 1}"
        )

        print(
            "Type:",
            type(item),
        )

        # ----------------------------------------------------
        # Try converting result to dictionary
        # ----------------------------------------------------

        if hasattr(
            item,
            "to_dict",
        ):

            try:

                data = item.to_dict()

                print()
                print(
                    "Result dictionary:"
                )

                print(data)

            except Exception as error:

                print()
                print(
                    "Could not convert result "
                    "to dictionary:"
                )

                print(error)

        else:

            print()
            print(
                "Raw result:"
            )

            print(item)

    print()
    print("=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    main()