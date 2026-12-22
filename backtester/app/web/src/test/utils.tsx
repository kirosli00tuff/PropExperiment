import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { App } from "../App";
import type { Api } from "../api/client";
import { ApiProvider } from "../lib/context";
import type { ReactNode } from "react";

export function renderApp(api: Api, route = "/backtest") {
  return render(
    <ApiProvider api={api} pollMs={5}>
      <MemoryRouter initialEntries={[route]}>
        <App />
      </MemoryRouter>
    </ApiProvider>,
  );
}

export function renderIn(api: Api, ui: ReactNode, route = "/") {
  return render(
    <ApiProvider api={api} pollMs={5}>
      <MemoryRouter initialEntries={[route]}>{ui}</MemoryRouter>
    </ApiProvider>,
  );
}
