import { api, formatDuration, formatPercent, formatTime } from "../app.js";
import { progressRing } from "../components/progressRing.js";

export async function renderProfile(view) {
  const [profile, chapter0, chapter1] = await Promise.all([
    api("/api/profile"),
    api("/api/stats/chapter/chapter_0"),
    api("/api/stats/chapter/chapter_1"),
  ]);
  const modules = [...chapter0.modules, ...chapter1.modules];

  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">Profile</p>
      <h1>${profile.display_name}</h1>
      <p>Local learner ID: ${profile.id}</p>
    </section>
    <section class="profile-grid">
      <article class="panel">
        <h2>Summary</h2>
        <dl class="profile-list">
          <div><dt>Total questions solved</dt><dd>${profile.total_questions}</dd></div>
          <div><dt>Overall accuracy</dt><dd>${formatPercent(profile.overall_accuracy)}</dd></div>
          <div><dt>Total practice time</dt><dd>${formatDuration(profile.total_practice_seconds)}</dd></div>
          <div><dt>Total sessions</dt><dd>${profile.total_sessions}</dd></div>
          <div><dt>Best streak</dt><dd>${profile.best_streak}</dd></div>
        </dl>
      </article>
      <article class="panel">
        <h2>Chapter accuracy</h2>
        <div class="ring-row">
          ${progressRing("Chapter 0", chapter0.accuracy)}
          ${progressRing("Chapter 1", chapter1.accuracy)}
        </div>
      </article>
    </section>
    <section class="panel">
      <div class="panel-title"><h2>Module performance</h2></div>
      <div class="module-performance">
        ${modules.map((module) => `
          <div>
            <span>${module.title}</span>
            <strong>${formatPercent(module.accuracy)}</strong>
            <small>${module.total_questions} solved · ${formatTime(module.average_time_ms)}</small>
          </div>
        `).join("")}
      </div>
    </section>
  `;
}
