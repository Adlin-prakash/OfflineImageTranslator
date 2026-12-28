import {
    createContext,
    useContext,
    useEffect,
    useMemo,
    useState,
} from "react";

import {
    lightColors,
    darkColors,
} from "./themeTokens";


// ============================================================
// CONTEXT
// ============================================================

const ColorModeContext = createContext({
    mode: "light",
    toggleColorMode: () => {},
});


// ============================================================
// HOOK
// ============================================================

export function useColorMode() {
    return useContext(ColorModeContext);
}


// ============================================================
// camelCase -> kebab-case
//
// bgCard       -> bg-card
// textPrimary  -> text-primary
// primaryHover -> primary-hover
// ============================================================

function toCssVariableName(name) {
    return name.replace(
        /[A-Z]/g,
        (letter) => `-${letter.toLowerCase()}`
    );
}


// ============================================================
// APPLY CSS VARIABLES
// ============================================================

function setCssVariables(colors) {
    const root = document.documentElement;

    Object.entries(colors).forEach(
        ([name, value]) => {
            const variableName =
                `--${toCssVariableName(name)}`;

            root.style.setProperty(
                variableName,
                value
            );
        }
    );
}


// ============================================================
// PROVIDER
// ============================================================

export function ThemeWithCSSVars({ children }) {
    const [mode, setMode] = useState(() => {
        const savedTheme =
            localStorage.getItem("theme");

        return savedTheme === "dark"
            ? "dark"
            : "light";
    });


    // --------------------------------------------------------
    // CURRENT COLORS
    // --------------------------------------------------------

    const colors = useMemo(
        () =>
            mode === "dark"
                ? darkColors
                : lightColors,
        [mode]
    );


    // --------------------------------------------------------
    // TOGGLE
    // --------------------------------------------------------

    function toggleColorMode() {
        setMode((previousMode) =>
            previousMode === "light"
                ? "dark"
                : "light"
        );
    }


    // --------------------------------------------------------
    // APPLY THEME
    // --------------------------------------------------------

    useEffect(() => {
        localStorage.setItem(
            "theme",
            mode
        );

        document.documentElement.classList.toggle(
            "dark",
            mode === "dark"
        );

        document.documentElement.dataset.theme =
            mode;

        setCssVariables(colors);
    }, [mode, colors]);


    // --------------------------------------------------------
    // CONTEXT
    // --------------------------------------------------------

    const contextValue = useMemo(
        () => ({
            mode,
            toggleColorMode,
        }),
        [mode]
    );


    return (
        <ColorModeContext.Provider value={contextValue}>
            {children}
        </ColorModeContext.Provider>
    );
}