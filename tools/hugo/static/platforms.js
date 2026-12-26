/* Platform switch. The Markdown stays plain; these conventions decide what belongs to a platform:
 *   heading with a colored square       the whole section   (🟦 GitHub, 🟧 GitLab)
 *   heading with ⚖️                       comparison section, needs both platforms
 *   paragraph, list item, table row that starts with a square
 *   table column whose header starts with a square
 *   code block directly below a paragraph that starts with a square: the paragraph becomes the
 *   caption, and such examples in a row are placed side by side.
 * tools/dokuwiki-platform.py applies the same rules for the DokuWiki export.
 * The choice is kept in localStorage and can be linked: ?show=github */
(() => {
  const PLATFORMS = ["github", "gitlab"];
  const SQUARE = { "🟦": "github", "🟧": "gitlab" };
  const main = document.querySelector("main");
  const KEY = "git-tutorial-platforms";
  const tag = (el, ps) => { el.dataset.platforms = ps.join(" "); };
  const squares = text => [...text].filter(ch => SQUARE[ch]).map(ch => SQUARE[ch]);
  const leading = text => { const m = text.trim().match(/^[🟦🟧]+/u); return m ? squares(m[0]) : []; };

  /* 1. examples: a marked paragraph with the code block below it */
  const isCode = el => !!el?.matches?.(".highlight, pre:not(.mermaid)");
  const isExample = el => el?.tagName === "P" && leading(el.textContent).length === 1 && isCode(el.nextElementSibling);
  let el = main.firstElementChild;
  while (el) {
    if (!isExample(el)) { el = el.nextElementSibling; continue; }
    const grid = document.createElement("div");
    grid.className = "sbs";
    el.before(grid);
    const seen = new Set();
    let next = el;
    while (isExample(next)) {
      const caption = next, block = caption.nextElementSibling, p = leading(caption.textContent)[0];
      if (seen.has(p)) break;                       /* same platform again: a new example */
      seen.add(p);
      next = block.nextElementSibling;
      const card = document.createElement("div");
      card.className = "example"; card.dataset.platform = p; tag(card, [p]);
      const cap = document.createElement("div");
      cap.className = "cap";
      const b = document.createElement("button");
      b.type = "button"; b.textContent = "Copy";
      const text = block.querySelector("code").textContent;
      b.onclick = () => navigator.clipboard.writeText(text).then(() => { b.textContent = "Copied"; setTimeout(() => { b.textContent = "Copy"; }, 1500); });
      cap.append(caption, b); card.append(cap, block); grid.append(card);
    }
    el = grid.nextElementSibling;
  }

  /* 2. sections: tag every element below a marked heading */
  const stack = [];
  for (const el of [...main.children]) {
    const h = /^H([1-6])$/.exec(el.tagName);
    if (h) {
      const level = +h[1];
      while (stack.length && stack.at(-1).level >= level) stack.pop();
      const ps = el.textContent.includes("⚖") ? ["compare"] : squares(el.textContent);
      if (ps.length) stack.push({ level, ps });
    }
    if (stack.length) tag(el, stack.at(-1).ps);
    else if (el.tagName === "P" && leading(el.textContent).length) tag(el, leading(el.textContent));
  }
  main.querySelectorAll("li, tbody tr").forEach(el => {
    const p = leading((el.cells ? el.cells[0] : el).textContent);
    if (p.length) tag(el, p);
  });

  /* 3. table columns */
  main.querySelectorAll("table").forEach(t => {
    [...(t.tHead?.rows[0]?.cells ?? [])].forEach((th, i) => {
      const p = leading(th.textContent);
      if (p.length) for (const row of t.rows) if (row.cells[i]) tag(row.cells[i], p);
    });
    const w = document.createElement("div");
    w.className = "table-wrap";
    if (t.dataset.platforms) tag(w, t.dataset.platforms.split(" "));
    t.replaceWith(w); w.append(t);
  });

  /* 4. a note in place of a hidden comparison section */
  main.querySelectorAll('h2[data-platforms="compare"]').forEach(h => {
    const p = document.createElement("p");
    p.className = "note"; p.dataset.compareNote = "";
    p.append(`“${h.textContent.replace(/[⚖️]/gu, "").trim()}” compares the platforms and is hidden while you read only one. `);
    const b = document.createElement("button");
    b.type = "button"; b.textContent = "Show it";
    b.onclick = () => { forceCompare = true; apply(); };
    p.append(b); h.before(p);
  });

  /* 5. contents of this chapter below its entry in the navigation */
  const active = document.querySelector("nav.chapters a.active");
  if (active) {
    const ol = document.createElement("ol");
    ol.className = "toc";
    main.querySelectorAll("h2[id]").forEach(h => {
      const li = document.createElement("li"), a = document.createElement("a");
      a.href = "#" + h.id; a.textContent = h.textContent; li.append(a); ol.append(li);
      if (h.dataset.platforms) tag(li, h.dataset.platforms.split(" "));
    });
    active.after(ol);
  }

  /* 6. state */
  const boxes = Object.fromEntries(PLATFORMS.map(p => [p, document.querySelector(`.switch input[value=${p}]`)]));
  let forceCompare = false;
  const fromUrl = new URLSearchParams(location.search).get("show");
  let stored = null;
  try { stored = localStorage.getItem(KEY); } catch { /* storage blocked */ }
  let chosen = (fromUrl ?? stored ?? "").toLowerCase().split(",").filter(p => PLATFORMS.includes(p));
  if (!chosen.length) chosen = [...PLATFORMS];

  function apply() {
    PLATFORMS.forEach(p => { boxes[p].checked = chosen.includes(p); boxes[p].disabled = chosen.length === 1 && chosen[0] === p; });
    const compare = chosen.length > 1 || forceCompare;
    document.querySelectorAll("[data-platforms]").forEach(e => {
      const p = e.dataset.platforms.split(" ");
      e.hidden = !(p.includes("compare") ? compare : p.some(x => chosen.includes(x)));
    });
    /* a comparison that was asked for is shown completely */
    if (forceCompare) main.querySelectorAll('[data-platforms="compare"] [data-platforms]').forEach(e => { e.hidden = false; });
    document.querySelectorAll("[data-compare-note]").forEach(p => { p.hidden = compare; });
    main.querySelectorAll(".sbs").forEach(g => {
      const n = [...g.children].filter(c => !c.hidden).length;
      g.classList.toggle("single", n === 1);
      if (n === 0) g.hidden = true;
      else if (!g.dataset.platforms) g.hidden = false;
    });
    window.renderMermaid?.();
  }
  document.querySelector(".switch").addEventListener("change", () => {
    chosen = PLATFORMS.filter(p => boxes[p].checked);
    forceCompare = false;
    try { localStorage.setItem(KEY, chosen.join(",")); } catch { /* storage blocked */ }
    /* keep the reader's place: remember the first visible heading */
    const anchor = [...main.querySelectorAll("h1, h2, h3")].find(h => !h.hidden && h.getBoundingClientRect().bottom > 60);
    const top = anchor?.getBoundingClientRect().top;
    apply();
    if (anchor && !anchor.hidden) window.scrollBy(0, anchor.getBoundingClientRect().top - top);
  });
  if (fromUrl) try { localStorage.setItem(KEY, chosen.join(",")); } catch { /* storage blocked */ }
  apply();
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
})();
