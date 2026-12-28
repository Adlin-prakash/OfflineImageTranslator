import React from "react";


// ============================================================
// APPLICATION LAYOUT
// ============================================================

export function AppLayout({ children }) {
    return (
        <div
            className="
                relative
                min-h-screen
                w-full
                overflow-x-hidden
                bg-[var(--bg)]
                font-[var(--sans)]
                text-[var(--text-primary)]
            "
        >
            {/* Background glow */}
            <div
                className="
                    pointer-events-none
                    fixed
                    left-1/2
                    top-[-200px]
                    z-0
                    h-[600px]
                    w-[1000px]
                    -translate-x-1/2
                    rounded-full
                    opacity-60
                    blur-2xl
                    [background:radial-gradient(circle,var(--accent-bg)_0%,transparent_70%)]
                "
            />

            <div
                className="
                    relative
                    z-10
                    flex
                    min-h-screen
                    flex-col
                "
            >
                {children}
            </div>
        </div>
    );
}


// ============================================================
// MAIN CONTENT
// ============================================================

export function MainContent({ children }) {
    return (
        <main
            className="
                relative
                z-[1]
                mx-auto
                my-[72px]
                flex
                min-h-[calc(100vh-144px)]
                w-full
                max-w-[1120px]
                flex-1
                flex-col
                px-4
                py-10
                sm:px-6
            "
        >
            {children}
        </main>
    );
}


// ============================================================
// HEADER
// ============================================================

export function HeaderLayout({
    logo,
    title,
    description,
    extra,
}) {
    return (
        <header
            className="
                fixed
                left-0
                right-0
                top-0
                z-[1000]
                flex
                h-[72px]
                items-center
                gap-4
                border-b
                border-[var(--border)]
                bg-[var(--topbar-bg)]
                px-5
                shadow-[var(--shadow)]
                backdrop-blur-[12px]
                sm:px-[36px]
            "
        >
            {logo && (
                <div
                    className="
                        flex
                        h-[44px]
                        w-[44px]
                        shrink-0
                        items-center
                        justify-center
                        rounded-[12px]
                        border
                        border-[var(--border)]
                        bg-[image:var(--card-header-gradient)]
                        text-[32px]
                        shadow-[0_4px_12px_rgba(0,0,0,0.05)]
                    "
                >
                    {logo}
                </div>
            )}

            <div className="min-w-0 flex-1">
                <h1
                    className="
                        m-0
                        truncate
                        bg-[image:var(--accent-gradient)]
                        bg-clip-text
                        text-lg
                        font-[var(--heading)]
                        font-bold
                        tracking-[-0.02em]
                        text-transparent
                        sm:text-[20px]
                    "
                >
                    {title}
                </h1>

                {description && (
                    <p
                        className="
                            mb-0
                            mt-[2px]
                            truncate
                            text-[13px]
                            text-[var(--text-muted)]
                        "
                    >
                        {description}
                    </p>
                )}
            </div>

            {extra && (
                <div className="ml-auto flex items-center">
                    {extra}
                </div>
            )}
        </header>
    );
}


// ============================================================
// FOOTER
// ============================================================

export function FooterLayout({ children }) {
    return (
        <footer
            className="
                fixed
                bottom-0
                left-0
                right-0
                z-[1000]
                flex
                h-[60px]
                items-center
                justify-center
                border-t
                border-[var(--border)]
                bg-[var(--sidebar-bg)]
                px-5
                text-[13px]
                text-[var(--text-muted)]
                backdrop-blur-[12px]
            "
        >
            <p className="m-0 text-center">
                {children}
            </p>
        </footer>
    );
}


// ============================================================
// BASE CARD
// ============================================================

export function BaseCard({
    children,
    className = "",
}) {
    return (
        <section
            className={`
                rounded-[20px]
                border
                border-[var(--card-border)]
                bg-[var(--bg-card)]
                p-6
                text-[var(--text-primary)]
                shadow-[var(--card-shadow)]
                backdrop-blur-[16px]
                transition-all
                duration-200
                sm:p-8
                ${className}
            `}
        >
            {children}
        </section>
    );
}


// ============================================================
// RESULT CARD
// ============================================================

export function ResultCard({
    children,
    title,
}) {
    return (
        <BaseCard className="mt-8 bg-[image:var(--card-header-gradient)]">
            {title && (
                <h2
                    className="
                        mb-[20px]
                        mt-0
                        text-[20px]
                        font-[var(--heading)]
                        font-bold
                        text-[var(--text-heading)]
                    "
                >
                    {title}
                </h2>
            )}

            {children}
        </BaseCard>
    );
}


// ============================================================
// PREVIEW CARD
// ============================================================

export function PreviewCard({
    title,
    badge,
    children,
}) {
    return (
        <section
            className="
                flex
                h-full
                flex-col
                rounded-[20px]
                border
                border-[var(--card-border)]
                bg-[var(--bg-card)]
                p-6
                text-[var(--text-primary)]
                shadow-[var(--card-shadow)]
                backdrop-blur-[16px]
            "
        >
            <div
                className="
                    mb-4
                    flex
                    items-center
                    justify-between
                "
            >
                <h3
                    className="
                        m-0
                        font-[var(--heading)]
                        text-base
                        font-semibold
                        text-[var(--text-heading)]
                    "
                >
                    {title}
                </h3>

                {badge && (
                    <span
                        className="
                            rounded-full
                            border
                            border-[var(--accent-border)]
                            bg-[var(--accent-bg)]
                            px-2.5
                            py-1
                            text-xs
                            font-medium
                            text-[var(--accent)]
                        "
                    >
                        {badge}
                    </span>
                )}
            </div>

            <div className="flex flex-1 flex-col">
                {children}
            </div>
        </section>
    );
}


// ============================================================
// DROPZONE
// ============================================================

export function DropzoneArea({
    isDragging,
    onDragOver,
    onDragLeave,
    onDrop,
    children,
}) {
    return (
        <label
            htmlFor="image-upload"
            onDragOver={onDragOver}
            onDragLeave={onDragLeave}
            onDrop={onDrop}
            className={`
                group
                flex
                min-h-[150px]
                cursor-pointer
                flex-col
                items-center
                justify-center
                rounded-[14px]
                border-2
                border-dashed
                bg-[var(--bg-card)]
                px-4
                py-4
                transition-all
                duration-200
                ease-[cubic-bezier(0.4,0,0.2,1)]

                ${
                    isDragging
                        ? `
                            -translate-y-[1px]
                            border-[var(--upload-hover-border)]
                            bg-[var(--upload-hover-bg)]
                            shadow-[0_6px_16px_rgba(0,0,0,0.04)]
                        `
                        : `
                            border-[var(--upload-border)]
                            hover:-translate-y-[1px]
                            hover:border-[var(--upload-hover-border)]
                            hover:bg-[var(--upload-hover-bg)]
                            hover:shadow-[0_6px_16px_rgba(0,0,0,0.04)]
                        `
                }
            `}
        >
            {children}
        </label>
    );
}


// ============================================================
// SELECT INPUT
// ============================================================

export function SelectInput({
    id,
    value,
    onChange,
    options = [],
}) {
    return (
        <div
            className="
                mt-6
                flex
                flex-col
                gap-2
                min-[601px]:flex-row
                min-[601px]:items-center
                min-[601px]:gap-[14px]
            "
        >
            <label
                htmlFor={id}
                className="
                    font-semibold
                    text-[14px]
                    text-[var(--text-primary)]
                "
            >
                Target Language
            </label>

            <select
                id={id}
                value={value}
                onChange={onChange}
                className="
                    cursor-pointer
                    rounded-[10px]
                    border
                    border-[var(--input-border)]
                    bg-[var(--input-bg)]
                    px-4
                    py-[11px]
                    text-[14px]
                    text-[var(--input-text)]
                    outline-none
                    transition-all
                    duration-200
                    focus:border-[var(--primary)]
                    focus:ring-4
                    focus:ring-[var(--accent-bg)]
                "
            >
                {options.map((option) => (
                    <option
                        key={option.value}
                        value={option.value}
                    >
                        {option.label}
                    </option>
                ))}
            </select>
        </div>
    );
}


// ============================================================
// PRIMARY BUTTON
// ============================================================

export function PrimaryButton({
    children,
    onClick,
    disabled,
    className = "",
}) {
    return (
        <button
            type="button"
            onClick={onClick}
            disabled={disabled}
            className={`
                mt-6
                inline-flex
                w-full
                items-center
                justify-center
                gap-2
                rounded-[12px]
                border-0
                bg-[image:var(--btn-gradient)]
                px-[28px]
                py-[14px]
                font-[var(--heading)]
                text-[15px]
                font-semibold
                text-[var(--white-text)]
                shadow-[0_4px_14px_rgba(79,70,229,0.3)]
                transition-all
                duration-200
                ease-[cubic-bezier(0.4,0,0.2,1)]
                hover:enabled:-translate-y-[1px]
                hover:enabled:bg-[image:var(--btn-gradient-hover)]
                hover:enabled:shadow-[0_6px_20px_rgba(79,70,229,0.4)]
                active:enabled:translate-y-[1px]
                disabled:cursor-not-allowed
                disabled:opacity-50
                disabled:shadow-none
                ${className}
            `}
        >
            {children}
        </button>
    );
}


// ============================================================
// SUCCESS BUTTON
// ============================================================

export function SuccessButton({
    children,
    onClick,
    className = "",
}) {
    return (
        <button
            type="button"
            onClick={onClick}
            className={`
                inline-flex
                items-center
                justify-center
                gap-2
                rounded-[12px]
                border-0
                bg-[image:var(--btn-success-gradient)]
                px-[28px]
                py-[14px]
                font-[var(--heading)]
                text-[15px]
                font-semibold
                text-[var(--white-text)]
                shadow-[0_4px_14px_rgba(16,185,129,0.3)]
                transition-all
                duration-200
                ease-[cubic-bezier(0.4,0,0.2,1)]
                hover:-translate-y-[1px]
                hover:bg-[image:var(--btn-success-gradient-hover)]
                hover:shadow-[0_6px_20px_rgba(16,185,129,0.4)]
                active:translate-y-[1px]
                ${className}
            `}
        >
            {children}
        </button>
    );
}


// ============================================================
// STAT CARD
// ============================================================

export function StatCard({
    label,
    value,
}) {
    return (
        <div
            className="
                flex
                flex-1
                flex-col
                gap-[4px]
                rounded-[12px]
                border
                border-[var(--border)]
                bg-[var(--bg-card)]
                p-[16px_24px]
            "
        >
            <strong
                className="
                    bg-[image:var(--accent-gradient)]
                    bg-clip-text
                    text-[32px]
                    font-[var(--heading)]
                    font-extrabold
                    text-transparent
                "
            >
                {value}
            </strong>

            <span
                className="
                    text-[13px]
                    font-medium
                    text-[var(--text-muted)]
                "
            >
                {label}
            </span>
        </div>
    );
}


// ============================================================
// EMPTY PREVIEW
// ============================================================

export function EmptyPreviewState({
    icon,
    message,
}) {
    return (
        <div
            className="
                flex
                min-h-[300px]
                flex-1
                items-center
                justify-center
                rounded-[12px]
                border-2
                border-dashed
                border-[var(--border)]
                bg-[var(--empty-preview-bg)]
                p-6
                text-center
                text-sm
                text-[var(--empty-preview-text)]
            "
        >
            <div
                className="
                    flex
                    flex-col
                    items-center
                    gap-3
                "
            >
                {icon}

                <span>
                    {message}
                </span>
            </div>
        </div>
    );
}


// ============================================================
// ERROR
// ============================================================

export function ErrorBanner({
    message,
}) {
    return (
        <div
            className="
                mt-[20px]
                rounded-[12px]
                border
                border-[var(--danger)]
                bg-[var(--bg-danger-subtle)]
                p-[14px_18px]
                text-[14px]
                font-medium
                text-[var(--danger)]
            "
        >
            {message}
        </div>
    );
}