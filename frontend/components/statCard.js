export function statCard(label, value, detail = "") {
  return `
    <article class="stat-card">
      <p>${label}</p>
      <strong>${value}</strong>
      ${detail ? `<span>${detail}</span>` : ""}
    </article>
  `;
}
