import { BrowserRouter } from "react-router";
import { createRoot } from "react-dom/client";
import { OturumProvider } from "./context/OturumContext";
import { SepetProvider } from "./context/SepetContext";
import { App } from "./App";
import "./style.css";
createRoot(document.getElementById("root")!).render(
  <BrowserRouter>
    <OturumProvider>
      <SepetProvider>
        <App />
      </SepetProvider>
    </OturumProvider>
  </BrowserRouter>,
);
