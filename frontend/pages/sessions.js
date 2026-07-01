import { api } from "../app.js";
import { sessionTable } from "../components/sessionTable.js";

export async function renderSessions(view) {
  const data = await api("/api/sessions");
  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">History</p>
      <h1>Past sessions</h1>
      <p>Every uninterrupted practice run is saved locally.</p>
    </section>
    <section class="panel">
      ${sessionTable(data.sessions)}
    </section>
  `;
}
