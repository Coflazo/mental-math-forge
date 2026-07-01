import { formatPercent } from "../app.js";

export function moduleCard(module) {
  return `
    <article class="module-card">
      <div>
        <p class="eyebrow">${module.group || "Module"}</p>
        <h3>${module.title}</h3>
        <p>${module.description}</p>
      </div>
      <div class="example">${module.example}</div>
      <dl class="mini-stats">
        <div><dt>Best streak</dt><dd>${module.best_streak || 0}</dd></div>
        <div><dt>Accuracy</dt><dd>${formatPercent(module.accuracy)}</dd></div>
        <div><dt>Total solved</dt><dd>${module.total_questions || 0}</dd></div>
      </dl>
      <button class="button primary" data-nav="#/practice/${module.chapter_id || "chapter_0"}/${module.module_id}">Start Practice</button>
    </article>
  `;
}
