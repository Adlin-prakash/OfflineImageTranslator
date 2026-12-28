import { useColorMode } from "./ThemeWithCSSVars";

export default function ThemeSwitching() {
    const {
        mode,
        toggleColorMode,
    } = useColorMode();

    const isDark = mode === "dark";

    return (
        <button
            type="button"
            onClick={toggleColorMode}
            aria-label={
                isDark
                    ? "Switch to light mode"
                    : "Switch to dark mode"
            }
            className="
                inline-flex
                items-center
                gap-2
                rounded-[10px]
                border
                border-[var(--border)]
                bg-[var(--bg-card)]
                px-3
                py-2
                text-[13px]
                font-semibold
                text-[var(--text-primary)]
                shadow-[var(--shadow)]
                backdrop-blur-[12px]
                transition-all
                duration-200
                hover:-translate-y-[1px]
                hover:border-[var(--accent-border)]
                hover:bg-[var(--accent-bg)]
                active:translate-y-0
            "
        >
            <span className="text-[16px]">
                {isDark ? "☀️" : "🌙"}
            </span>

            <span>
                {isDark ? "Light" : "Dark"}
            </span>
        </button>
    );
}