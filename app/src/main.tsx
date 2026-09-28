import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/plus-jakarta-sans";
import "katex/dist/katex.min.css";
import "./styles.css";
import App from "./App";
import { startCloud } from "./cloud";

startCloud();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
