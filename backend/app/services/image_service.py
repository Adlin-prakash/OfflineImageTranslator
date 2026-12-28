from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import (
    ALLOWED_EXTENSIONS,
    MAX_FILE_SIZE_BYTES,
    UPLOAD_DIR,
)


class ImageService:

    async def save_uploaded_image(
        self,
        image: UploadFile,
    ) -> Path:

        if not image.filename:

            raise ValueError(
                "Image filename is missing"
            )

        extension = (
            Path(
                image.filename
            ).suffix.lower()
        )

        if extension not in ALLOWED_EXTENSIONS:

            raise ValueError(
                f"Unsupported image format: {extension}"
            )

        content = await image.read()

        if len(content) > MAX_FILE_SIZE_BYTES:

            raise ValueError(
                "Image size cannot exceed "
                f"{MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB"
            )

        unique_filename = (
            f"{uuid4()}{extension}"
        )

        file_path = (
            UPLOAD_DIR
            / unique_filename
        )

        file_path.write_bytes(
            content
        )

        return file_path