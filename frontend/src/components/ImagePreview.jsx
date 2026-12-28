import {
    PreviewCard,
    EmptyPreviewState,
} from "./styles";

function ImagePreview({
    title,
    src,
}) {
    return (
        <PreviewCard
            title={title}
            badge={src ? "Ready" : null}
        >
            {src ? (
                <div
                    className="
                        flex
                        min-h-[300px]
                        w-full
                        items-center
                        justify-center
                        overflow-hidden
                        rounded-[12px]
                        border
                        border-[var(--border)]
                        bg-[var(--preview-bg)]
                        p-3
                    "
                >
                    <img
                        src={src}
                        alt={title}
                        className="
                            max-h-[500px]
                            max-w-full
                            rounded-[8px]
                            object-contain
                        "
                    />
                </div>
            ) : (
                <EmptyPreviewState
                    icon={
                        <svg
                            width="32"
                            height="32"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="1.5"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                        >
                            <rect
                                width="18"
                                height="18"
                                x="3"
                                y="3"
                                rx="2"
                                ry="2"
                            />

                            <circle
                                cx="9"
                                cy="9"
                                r="2"
                            />

                            <path
                                d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"
                            />
                        </svg>
                    }
                    message="No image uploaded yet"
                />
            )}
        </PreviewCard>
    );
}

export default ImagePreview;