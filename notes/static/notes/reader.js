const themeToggle = document.querySelector("[data-theme-toggle]");
const themeKey = "technical-journal-reader-theme";

function applyTheme(night) {
  document.documentElement.dataset.readerTheme = night ? "night" : "day";
  themeToggle.setAttribute("aria-pressed", String(night));
}

let night = matchMedia("(prefers-color-scheme: dark)").matches;
try {
  const saved = localStorage.getItem(themeKey);
  if (saved !== null) night = saved === "night";
} catch {
  // The reader still works when storage is disabled.
}

applyTheme(night);
themeToggle.hidden = false;
themeToggle.addEventListener("click", () => {
  night = !night;
  applyTheme(night);
  try {
    localStorage.setItem(themeKey, night ? "night" : "day");
  } catch {
    // The preference applies to this page.
  }
});

const links = [...document.querySelectorAll(".story-index a")];
const sections = links.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1))));

if (sections.length) {
  let scheduled = false;
  function highlightSection() {
    scheduled = false;
    const active = sections.findLastIndex(section => section.getBoundingClientRect().top <= 100);
    links.forEach((link, index) => {
      if (index === active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  function scheduleHighlight() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(highlightSection);
  }
  addEventListener("scroll", scheduleHighlight, { passive: true });
  addEventListener("resize", scheduleHighlight);
  scheduleHighlight();
}

for (const code of document.querySelectorAll(".story-body pre > code")) {
  const block = code.parentElement;
  const frame = document.createElement("figure");
  frame.className = "code-frame";
  const caption = document.createElement("figcaption");
  const language = document.createElement("span");
  language.textContent = [...code.classList].find(name => name.startsWith("language-"))?.slice(9) || "Codice";
  caption.append(language);
  block.before(frame);
  frame.append(caption, block);

  if (!navigator.clipboard?.writeText) continue;
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Copia";
  button.setAttribute("aria-label", `Copia blocco ${language.textContent}`);
  const status = document.createElement("span");
  status.className = "copy-status";
  status.setAttribute("role", "status");
  caption.append(status, button);

  let reset;
  button.addEventListener("click", async () => {
    clearTimeout(reset);
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copiato";
      status.textContent = "Codice copiato";
    } catch {
      status.textContent = "Copia non disponibile";
    }
    reset = setTimeout(() => {
      button.textContent = "Copia";
      status.textContent = "";
    }, 2500);
  });
}
