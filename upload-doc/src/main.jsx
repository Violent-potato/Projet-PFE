
import { StrictMode, useState } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";

import App from "./App.jsx";
import CvCorrection from "./components/CvCorrection.jsx";

function Main() {
  const [activePage, setActivePage] = useState("analysis");

  return (
    <StrictMode>
      <nav style={{
        display: "flex",
        justifyContent: "center",
        gap: "12px",
        padding: "20px",
        flexWrap: "wrap"
      }}>
        <button
          type="button"
          onClick={() => setActivePage("analysis")}
          disabled={activePage === "analysis"}
        >
          Importation et analyse du CV
        </button>

        <button
          type="button"
          onClick={() => setActivePage("correction")}
          disabled={activePage === "correction"}
        >
          Correction du CV
        </button>
      </nav>

      {activePage === "analysis" ? <App /> : <CvCorrection />}
    </StrictMode>
  );
}

createRoot(document.getElementById("root")).render(<Main />);
