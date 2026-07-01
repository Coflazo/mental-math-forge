import { api, prettyDate } from "../app.js";

export async function renderMistakes(view) {
  const data = await api("/api/mistakes");
  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">Review</p>
      <h1>Mistakes</h1>
      <p>Wrong answers are grouped with the method steps so you can repair the pattern.</p>
    </section>
    <section class="mistake-list">
      ${data.mistakes.length ? data.mistakes.map((mistake) => `
        <article class="mistake-card">
          <div>
            <p class="eyebrow">${prettyDate(mistake.answered_at)} · ${mistake.module_title}</p>
            <h3>${mistake.prompt}</h3>
            <p>Your answer: <strong>${mistake.user_answer}</strong> · Correct answer: <strong>${mistake.correct_answer}</strong></p>
            ${mistake.likely_issue ? `<p class="issue">Likely issue: ${mistake.likely_issue}</p>` : ""}
          </div>
          ${mistake.steps?.length ? `<ol>${mistake.steps.map((step) => `<li>${step}</li>`).join("")}</ol>` : ""}
        </article>
      `).join("") : `<div class="empty-list">No mistakes yet.</div>`}
    </section>
  `;
}
