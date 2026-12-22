import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { HashRouter } from "react-router-dom";
import pkg from "../package.json";
import { App } from "./App";
import { captureToken, createClient, type Api } from "./api/client";
import { ApiProvider } from "./lib/context";
import "./tokens.css";
import "./app.css";

async function start() {
  captureToken(); // the token leaves the address before anything else runs
  let api: Api = createClient();
  if (import.meta.env.MODE === "mock") {
    const { createMockApi } = await import("./api/mock");
    api = createMockApi();
  }
  createRoot(document.getElementById("root")!).render(
    <StrictMode>
      <ApiProvider api={api} appVersion={pkg.version}>
        <HashRouter>
          <App />
        </HashRouter>
      </ApiProvider>
    </StrictMode>,
  );
}
void start();
