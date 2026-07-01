import { api, formatPercent, formatTime } from "../app.js";
import { sessionTable } from "../components/sessionTable.js";
import { statCard } from "../components/statCard.js";

export async function renderDashboard(view) {
  const [overview, chapters] = await Promise.all([
    api("/api/stats/overview"),
    api("/api/chapters"),
  ]);

  const chapterCards = chapters.chapters.map((chapter) => `
    <article class="chapter-card">
      <p class="eyebrow">${chapter.id.replace("_", " ")}</p>
      <h3>${chapter.title}</h3>
      <p>${chapter.description}</p>
      <button class="button secondary" data-nav="#/chapter/${chapter.id}">Open Chapter</button>
    </article>
  `).join("");

  const highlights = overview.highlights;
  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">Local-first practice cockpit</p>
      <h1>Welcome back, Cagan.</h1>
      <p>Pick a chapter, answer fast, and let the local profile keep score.</p>
    </section>

    <section class="stat-grid">
      ${statCard("Questions solved today", overview.today.questions)}
      ${statCard("Today accuracy", formatPercent(overview.today.accuracy))}
      ${statCard("Average answer time", formatTime(overview.today.average_time_ms))}
      ${statCard("Current streak", overview.today.current_streak)}
    </section>

    <section class="section-row">
      <div>
        <h2>Chapters</h2>
        <div class="chapter-grid">${chapterCards}</div>
      </div>
      <aside class="side-panel">
        <h2>Progress highlights</h2>
        <div class="highlight-list">
          <p><span>Chapter 1 accuracy</span><strong>${formatPercent(highlights.chapter_1_accuracy)}</strong></p>
          <p><span>Complement mastery</span><strong>${formatPercent(highlights.complement_accuracy)}</strong></p>
          <p><span>Rounding accuracy</span><strong>${formatPercent(highlights.rounding_method_accuracy)}</strong></p>
          <p><span>Left-to-right accuracy</span><strong>${formatPercent(highlights.left_to_right_method_accuracy)}</strong></p>
        </div>
      </aside>
    </section>

    <section class="panel">
      <div class="panel-title">
        <h2>Recent sessions</h2>
        <button class="button ghost" data-nav="#/sessions">View all</button>
      </div>
      ${sessionTable(overview.recent_sessions)}
    </section>
  `;
}
