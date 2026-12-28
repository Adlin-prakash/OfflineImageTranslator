import { useState } from "react";

import {
    DropzoneArea,
} from "./styles";

function ImageUploader({
    onImageSelected,
}) {
    const [isDragging, setIsDragging] =
        useState(false);


    function validateAndSend(file) {
        if (!file) {
            return;
        }

        if (!file.type.startsWith("image/")) {
            alert(
                "Please select a valid image file."
            );

            return;
        }

        onImageSelected(file);
    }


    function handleChange(event) {
        const file =
            event.target.files?.[0];

        validateAndSend(file);

        event.target.value = "";
    }


    function handleDragOver(event) {
        event.preventDefault();

        event.stopPropagation();

        setIsDragging(true);
    }


    function handleDragLeave(event) {
        event.preventDefault();

        event.stopPropagation();

        setIsDragging(false);
    }


    function handleDrop(event) {
        event.preventDefault();

        event.stopPropagation();

        setIsDragging(false);

        const file =
            event.dataTransfer.files?.[0];

        validateAndSend(file);
    }


    return (
        <div className="w-full">
            <DropzoneArea
                isDragging={isDragging}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
            >
                <div
                    className="
                        mb-4
                        flex
                        h-5
                        w-5
                        items-center
                        justify-center
                        rounded-full
                        bg-[var(--accent-bg)]
                        text-[var(--accent)]
                        transition-transform
                        duration-200
                        group-hover:scale-105
                    "
                >
                    <svg
                        width="22"
                        height="22"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.8"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />

                        <polyline points="17 8 12 3 7 8" />

                        <line
                            x1="12"
                            y1="3"
                            x2="12"
                            y2="15"
                        />
                    </svg>
                </div>

                <h3
                    className="
                        m-0
                        text-center
                        text-sm
                        font-[var(--heading)]
                        font-bold
                        text-[var(--text-heading)]
                    "
                >
                    {isDragging
                        ? "Drop your image here"
                        : "Upload an image"}
                </h3>

                <p
                    className="
                        mb-3
                        mt-1
                        text-center
                        text-sm
                        leading-5
                        text-[var(--text-muted)]
                    "
                >
                    Drag and drop or browse files
                    <br />
                    PNG, JPG, JPEG, WEBP
                </p>

                <span
                    className="
                        inline-flex
                        items-center
                        justify-center
                        rounded-[10px]
                        border
                        border-[var(--accent-border)]
                        bg-[var(--accent-bg)]
                        px-4
                        py-1.5
                        text-xs
                        font-semibold
                        text-[var(--accent)]
                        transition-all
                        duration-200
                        group-hover:border-[var(--accent)]
                        group-hover:bg-[var(--accent)]
                        group-hover:text-[var(--white-text)]
                    "
                >
                    Browse Files
                </span>
            </DropzoneArea>

            <input
                id="image-upload"
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={handleChange}
                className="hidden"
            />
        </div>
    );
}

export default ImageUploader;