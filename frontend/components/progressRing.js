import { formatPercent } from "../app.js";

export function progressRing(label, accuracy) {
  const value = Math.max(0, Math.min(100, Number(accuracy || 0)));
  return `
    <div class="progress-ring" style="--value:${value}">
      <strong>${formatPercent(value)}</strong>
      <span>${label}</span>
    </div>
  `;
}
