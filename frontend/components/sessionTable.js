import { formatDuration, formatPercent, formatTime, prettyDate } from "../app.js";

export function sessionTable(sessions) {
  if (!sessions.length) {
    return `<div class="empty-list">No sessions yet. Open a chapter and start practicing.</div>`;
  }

  const rows = sessions.map((session) => `
    <tr>
      <td>${prettyDate(session.started_at)}</td>
      <td>${session.chapter_title || session.chapter_id}</td>
      <td>${session.module_title || session.module_id}</td>
      <td>${session.questions}</td>
      <td>${formatPercent(session.accuracy)}</td>
      <td>${formatTime(session.average_time_ms)}</td>
      <td>${formatDuration(session.duration_seconds)}</td>
    </tr>
  `).join("");

  return `
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            <th>Chapter</th>
            <th>Module</th>
            <th>Questions</th>
            <th>Accuracy</th>
            <th>Avg. time</th>
            <th>Duration</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  `;
}
