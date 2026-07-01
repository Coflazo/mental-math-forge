import { api } from "../app.js";
import { moduleCard } from "../components/moduleCard.js";

export async function renderChapters(view) {
  const chapters = await api("/api/chapters");
  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">Curriculum</p>
      <h1>Chapters</h1>
      <p>Chapter 0 is quick tricks. Chapter 1 trains left-to-right addition, subtraction, rounding, and complements.</p>
    </section>
    <section class="chapter-grid">
      ${chapters.chapters.map((chapter) => `
        <article class="chapter-card">
          <p class="eyebrow">${chapter.id.replace("_", " ")}</p>
          <h3>${chapter.title}</h3>
          <p>${chapter.description}</p>
          <button class="button primary" data-nav="#/chapter/${chapter.id}">Open Chapter</button>
        </article>
      `).join("")}
    </section>
  `;
}

export async function renderChapter(view, chapterId) {
  const [chapterStats, modules] = await Promise.all([
    api(`/api/stats/chapter/${chapterId}`),
    api(`/api/chapters/${chapterId}/modules`),
  ]);
  const title = chapterId === "chapter_1" ? "Chapter 1: A Little Give and Take" : "Chapter 0: Quick Tricks";
  const subtitle = chapterId === "chapter_1"
    ? "Mental addition and subtraction through left-to-right methods, rounding, and complements."
    : "Fast early drills for impressive calculations.";

  const groups = modules.modules.reduce((acc, module) => {
    const group = module.group || "Modules";
    acc[group] = acc[group] || [];
    acc[group].push(module);
    return acc;
  }, {});

  view.innerHTML = `
    <section class="page-header">
      <p class="eyebrow">${chapterId.replace("_", " ")}</p>
      <h1>${title}</h1>
      <p>${subtitle}</p>
      <div class="inline-stats">
        <span>${chapterStats.total_questions} solved</span>
        <span>${chapterStats.accuracy}% accuracy</span>
      </div>
    </section>
    ${Object.entries(groups).map(([group, items]) => `
      <section class="panel">
        <div class="panel-title"><h2>${group}</h2></div>
        <div class="module-grid">
          ${items.map(moduleCard).join("")}
        </div>
      </section>
    `).join("")}
  `;
}
