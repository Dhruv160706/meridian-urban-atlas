/* ============================================================================
   MERIDIAN 6.0 · Dynamic 3D Perspective Engine & Infographics Gallery
   • Spring-damped 3D card tilt + cursor-tracked specular glass sheen
   • Strictly GPU transform/opacity & disabled on prefers-reduced-motion
   • Loads verified local planning-visuals.json + city-media.json
   ============================================================================ */
(() => {
  "use strict";
  const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let rafId = 0;

  // Bind delegated 3D perspective tilt + specular light tracking
  if (!reduced) {
    let activeCard = null;
    document.addEventListener("pointermove", (e) => {
      const card = e.target.closest?.("[data-tilt3d]");
      if (activeCard && activeCard !== card) {
        activeCard.classList.remove("is-tilting");
        activeCard.style.setProperty("--rx", "0deg");
        activeCard.style.setProperty("--ry", "0deg");
        activeCard = null;
      }
      if (!card || e.pointerType === "touch") return;
      activeCard = card;
      if (rafId) cancelAnimationFrame(rafId);
      rafId = requestAnimationFrame(() => {
        const r = card.getBoundingClientRect();
        if (!r.width || !r.height) return;
        const px = (e.clientX - r.left) / r.width;
        const py = (e.clientY - r.top) / r.height;
        const maxDeg = card.dataset.tiltDeg ? +card.dataset.tiltDeg : 6.5;
        const rx = ((0.5 - py) * maxDeg).toFixed(2);
        const ry = ((px - 0.5) * maxDeg).toFixed(2);
        card.classList.add("is-tilting");
        card.style.setProperty("--rx", `${rx}deg`);
        card.style.setProperty("--ry", `${ry}deg`);
        card.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
        card.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
      });
    }, { passive: true });

    document.addEventListener("pointerleave", () => {
      if (activeCard) {
        activeCard.classList.remove("is-tilting");
        activeCard.style.setProperty("--rx", "0deg");
        activeCard.style.setProperty("--ry", "0deg");
        activeCard = null;
      }
    });
  }

  // Cached loaders for verified local infographics & city photos
  let visualsCache = null;
  async function loadVisuals() {
    if (visualsCache) return visualsCache;
    try {
      const r = await fetch("/frontend/assets/planning-visuals.json");
      visualsCache = r.ok ? await r.json() : [];
    } catch {
      visualsCache = [];
    }
    return visualsCache;
  }

  function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, (m) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
  }

  // Renders full architectural Infographic Bento Gallery inside any target host
  async function mountInfographicGallery(targetId, mode = "grid", offset = 0) {
    const el = document.getElementById(targetId);
    if (!el) return;
    const allItems = await loadVisuals();
    const items = offset ? allItems.slice(offset) : allItems;
    if (!items.length) { el.innerHTML = ""; return; }

    if (mode === "bento") {
      const spans = ["b-span-6", "b-span-3", "b-span-3", "b-span-4", "b-span-4", "b-span-4"];
      el.innerHTML = `<div class="uo-bento">${items.slice(0, 6).map((v, i) => {
        const isDiag = /svg|diagram|model|magnets|pathways|evolution/i.test(v.src + " " + v.title);
        return `<button type="button" class="uo-bento-card ${spans[i] || "b-span-4"} ${isDiag ? "is-diagram" : ""}" style="--bi:${i}" data-tilt3d data-tilt-deg="5" data-uo-lightbox="${esc(v.src)}" data-uo-lb-title="${esc(v.title + " — " + (v.credit || "Wikimedia") + " (" + (v.license || "") + ")")}">
          <img src="${esc(v.src)}" alt="${esc(v.alt || v.title)}" loading="lazy">
          <div class="uo-bento-scrim"></div>
          <div class="uo-bento-copy">
            <span class="uo-bento-kicker">${esc(v.license || "INFOGRAPHIC")} · PLATE 0${i + 1}</span>
            <h3>${esc(v.title)}</h3>
            <span>${esc(v.subtitle || "")}</span>
          </div>
        </button>`;
      }).join("")}</div>`;
      return;
    }

    el.innerHTML = `<div class="uo-info-strip">${items.map((v, i) => {
      const isDiag = /svg|diagram|model|magnets|pathways|evolution|heat-island/i.test(v.src + " " + v.title);
      return `<button type="button" class="uo-info-card ${isDiag ? "is-diagram" : ""}" style="--i:${i}" data-tilt3d data-tilt-deg="6" data-uo-lightbox="${esc(v.src)}" data-uo-lb-title="${esc(v.title + " — " + (v.credit || "") + " (" + (v.license || "") + ")")}">
        <img src="${esc(v.src)}" alt="${esc(v.alt || v.title)}" loading="lazy">
        <div class="uo-info-card-meta">
          <div><strong>${esc(v.title)}</strong><span>Zoom ↗</span></div>
          <small>${esc(v.subtitle || v.credit || "")}</small>
        </div>
      </button>`;
    }).join("")}</div>`;
  }

  // Renders full-bleed horizontal architectural city photography reel
  function mountCityReel(targetId) {
    const el = document.getElementById(targetId);
    if (!el || !window.UO?.STATE?.data?.cityMedia) return;
    const cm = window.UO.STATE.data.cityMedia;
    const entries = Object.entries(cm).slice(0, 14);
    el.innerHTML = `<div class="uo-city-reel">${entries.map(([key, m]) => {
      const label = key.replace(/-[a-z]{2}$/i, "").replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
      return `<button type="button" class="uo-city-card" data-tilt3d data-tilt-deg="6" data-uo-lightbox="${esc(m.src)}" data-uo-lb-title="${esc(label + " — " + (m.credit || "") + " (" + (m.license || "") + ")")}">
        <img src="${esc(m.src)}" alt="${esc(m.alt || label)}" loading="lazy">
        <div class="uo-bento-scrim"></div>
        <div class="uo-bento-copy">
          <span class="uo-bento-kicker">${esc(m.license || "PHOTO")}</span>
          <h3>${esc(label)}</h3>
        </div>
      </button>`;
    }).join("")}</div>`;
  }

  window.UOArch = { loadVisuals, mountInfographicGallery, mountCityReel };
})();
