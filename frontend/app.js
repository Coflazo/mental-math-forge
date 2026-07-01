import { renderChapter, renderChapters } from "./pages/chapter.js";
import { renderDashboard } from "./pages/dashboard.js";
import { renderMistakes } from "./pages/mistakes.js";
import { renderPractice } from "./pages/practice.js";
import { renderProfile } from "./pages/profile.js";
import { renderSessions } from "./pages/sessions.js";
import { renderNavbar } from "./components/navbar.js";

const app = document.querySelector("#app");

export const state = {
  activePractice: null,
};

export async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Request failed.");
  }
  return data;
}

export function navigate(hash) {
  window.location.hash = hash;
}

export function formatPercent(value) {
  return `${Number(value || 0).toFixed(1).replace(".0", "")}%`;
}

export function formatTime(ms) {
  if (!ms) return "0.0s";
  return `${(ms / 1000).toFixed(1)}s`;
}

export function formatDuration(seconds) {
  seconds = Number(seconds || 0);
  const minutes = Math.floor(seconds / 60);
  const rem = seconds % 60;
  if (minutes >= 60) {
    const hours = Math.floor(minutes / 60);
    return `${hours}h ${minutes % 60}m`;
  }
  return `${minutes}m ${rem}s`;
}

export function prettyDate(value) {
  if (!value) return "Open";
  return new Date(value).toLocaleString([], {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

async function endActivePractice() {
  const active = state.activePractice;
  if (!active?.sessionId || active.ended) return;
  active.ended = true;
  try {
    await api("/api/session/end", {
      method: "POST",
      body: JSON.stringify({ session_id: active.sessionId }),
    });
  } catch (error) {
    console.warn(error);
  }
}

function getRoute() {
  return window.location.hash.slice(1) || "/dashboard";
}

async function renderRoute() {
  const route = getRoute();
  if (!route.startsWith("/practice/")) {
    await endActivePractice();
    state.activePractice = null;
  }

  const [pathOnly] = route.split("?");
  const parts = pathOnly.split("/").filter(Boolean);

  app.innerHTML = renderNavbar(route) + `<main id="view" class="view"></main>`;
  const view = document.querySelector("#view");

  try {
    if (route === "/dashboard") {
      await renderDashboard(view);
    } else if (route === "/chapters") {
      await renderChapters(view);
    } else if (parts[0] === "chapter" && parts[1]) {
      await renderChapter(view, parts[1]);
    } else if (parts[0] === "practice" && parts[1] && parts[2]) {
      await renderPractice(view, parts[1], parts[2]);
    } else if (route === "/profile") {
      await renderProfile(view);
    } else if (route === "/sessions") {
      await renderSessions(view);
    } else if (route === "/mistakes") {
      await renderMistakes(view);
    } else {
      navigate("#/dashboard");
    }
  } catch (error) {
    view.innerHTML = `
      <section class="empty-state">
        <p class="eyebrow">Something went wrong</p>
        <h1>${error.message}</h1>
        <button class="button primary" data-nav="#/dashboard">Back to dashboard</button>
      </section>
    `;
  }
}

document.addEventListener("click", (event) => {
  const target = event.target.closest("[data-nav]");
  if (!target) return;
  event.preventDefault();
  navigate(target.dataset.nav);
});

window.addEventListener("hashchange", renderRoute);
window.addEventListener("beforeunload", () => {
  const active = state.activePractice;
  if (!active?.sessionId || active.ended) return;
  const payload = JSON.stringify({ session_id: active.sessionId });
  navigator.sendBeacon("/api/session/end", new Blob([payload], { type: "application/json" }));
});

renderRoute();
