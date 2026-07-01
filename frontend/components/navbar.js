const NAV_ITEMS = [
  ["#/dashboard", "Dashboard"],
  ["#/chapters", "Chapters"],
  ["#/sessions", "Sessions"],
  ["#/profile", "Profile"],
  ["#/mistakes", "Mistakes"],
];

export function renderNavbar(route) {
  const items = NAV_ITEMS.map(([href, label]) => {
    const active = route === href.slice(1) || (label === "Chapters" && route.startsWith("/chapter/"));
    return `<a class="${active ? "active" : ""}" href="${href}">${label}</a>`;
  }).join("");

  return `
    <aside class="sidebar">
      <div>
        <a class="brand" href="#/dashboard">
          <span class="mark">∑</span>
          <span>Mental Math Forge</span>
        </a>
        <nav class="nav-list">${items}</nav>
      </div>
      <p class="local-note">Local practice profile<br>Cagan</p>
    </aside>
  `;
}
