import React from "react";
import ReactDOM from "react-dom/client";

import FullPage from "./pages/fullpage.jsx";
import { ThemeWithCSSVars } from "./theme/ThemeWithCSSVars.jsx";

import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
    <React.StrictMode>
        <ThemeWithCSSVars>
            <FullPage />
        </ThemeWithCSSVars>
    </React.StrictMode>
);