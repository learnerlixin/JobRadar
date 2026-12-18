const $ = (id) => document.getElementById(id);
const fmt = new Intl.NumberFormat("zh-CN");

const state = {
  keyword: "",
  company: "",
  city: "",
  category: "",
  recruit: "社招",
  order: "publish",
  page: 1,
  pageSize: 20,
  total: 0,
};

const FILTERS = [
  ["keyword", "关键词"],
  ["company", "公司"],
  ["city", "城市"],
  ["category", "职类"],
];

let facets = { companies: [], cities: [], categories: [], groups: [] };
const COMBO_META = {
  company: { empty: "全部公司", options: [] },
  city: { empty: "全部城市", options: [] },
  category: { empty: "全部职类", options: [] },
};
let groupRank = new Map();
let currentItems = [];
let sourceRows = [];
let statsData = null;
let jobsReqId = 0;
let lastFocus = null;
let toastTimer = null;

/* ---------- helpers ---------- */

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function oneLine(s) {
  return String(s || "").replace(/\s+/g, " ").trim();
}

function hueOf(text) {
  let h = 2166136261;
  const s = String(text || "?");
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return Math.abs(h) % 360;
}

function initialOf(name) {
  const s = String(name || "?").trim();
  const m = s.match(/[A-Za-z0-9]/);
  return m ? m[0].toUpperCase() : (s[0] || "?");
}

function debounce(fn, ms) {
  let t = null;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), ms);
  };
}

function toast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 2200);
}

const ICON = {
  pin: '<path d="M12 21s7-5.7 7-11a7 7 0 1 0-14 0c0 5.3 7 11 7 11Z"/><circle cx="12" cy="10" r="2.4"/>',
  tag: '<path d="M20 13 13 20a2 2 0 0 1-2.8 0L4 13.8V4h9.8L20 10.2a2 2 0 0 1 0 2.8Z"/><circle cx="8.5" cy="8.5" r="1.2"/>',
  dept: '<path d="M4 21h16M6 21V5a1 1 0 0 1 1-1h7a1 1 0 0 1 1 1v16M15 9h3a1 1 0 0 1 1 1v11M9 7h3M9 11h3M9 15h3"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  doc: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
  out: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a1 1 0 0 1 1-1h9"/>',
  radar: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3"/><path d="M12 3.5v4M20.5 12h-4"/>',
  empty: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5M8 11h6"/>',
};

const metaItem = (icon, text) =>
  `<span class="meta-item"><svg viewBox="0 0 24 24" aria-hidden="true">${ICON[icon]}</svg>${esc(text)}</span>`;

/* ---------- URL state ---------- */

function readURL() {
  const p = new URLSearchParams(location.search);
  state.keyword = p.get("q") || "";
  state.company = p.get("company") || "";
  state.city = p.get("city") || "";
  state.category = p.get("category") || "";
  state.recruit = p.get("recruit") || "社招";
  state.order = p.get("order") === "found" ? "found" : "publish";
  state.page = Math.max(1, parseInt(p.get("page"), 10) || 1);
}

function syncURL() {
  const p = new URLSearchParams();
  if (state.keyword) p.set("q", state.keyword);
  if (state.company) p.set("company", state.company);
  if (state.city) p.set("city", state.city);
  if (state.category) p.set("category", state.category);
  if (state.recruit !== "社招") p.set("recruit", state.recruit);
  if (state.order !== "publish") p.set("order", state.order);
  if (state.page > 1) p.set("page", String(state.page));
  const qs = p.toString();
  history.replaceState(null, "", qs ? `?${qs}` : location.pathname);
}

function syncControls() {
  $("keyword").value = state.keyword;
  Object.keys(COMBO_META).forEach(updateComboLabel);
  document.querySelectorAll(".recruit-tab").forEach((el) => {
    el.classList.toggle("active", el.dataset.recruit === state.recruit);
  });
  document.querySelectorAll(".sort-tab").forEach((el) => {
    el.classList.toggle("active", el.dataset.order === state.order);
  });
  renderActiveFilters();
}

/* ---------- custom dropdown ---------- */

function setupCombos() {
  Object.keys(COMBO_META).forEach((field) => {
    const el = $("combo-" + field);
    const meta = COMBO_META[field];
    meta.el = el;
    meta.btn = el.querySelector(".combo-btn");
    meta.valueEl = el.querySelector(".combo-value");
    meta.pop = el.querySelector(".combo-pop");
    meta.search = el.querySelector(".combo-search input");
    meta.list = el.querySelector(".combo-list");

    meta.btn.addEventListener("click", (e) => {
      e.stopPropagation();
      if (el.classList.contains("open")) closeCombos();
      else openCombo(field);
    });
    meta.search.addEventListener("input", () => renderComboList(field));
    meta.search.addEventListener("keydown", (e) => {
      if (e.key === "Escape") { closeCombos(); return; }
      if (e.key === "Enter") {
        const first = meta.list.querySelector(".combo-opt");
        if (first) {
          applyFilter(field, first.dataset.value);
          closeCombos();
        }
      }
    });
    meta.list.addEventListener("click", (e) => {
      const opt = e.target.closest(".combo-opt");
      if (!opt) return;
      applyFilter(field, opt.dataset.value);
      closeCombos();
    });
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".combo")) closeCombos();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeCombos();
  });
}

function openCombo(field) {
  closeCombos();
  const meta = COMBO_META[field];
  meta.el.classList.add("open");
  meta.btn.setAttribute("aria-expanded", "true");
  meta.pop.hidden = false;
  meta.search.value = "";
  renderComboList(field);
  setTimeout(() => meta.search.focus(), 0);
}

function closeCombos() {
  Object.values(COMBO_META).forEach((meta) => {
    if (!meta.el) return;
    meta.el.classList.remove("open");
    if (meta.btn) meta.btn.setAttribute("aria-expanded", "false");
    if (meta.pop) meta.pop.hidden = true;
  });
}

function updateComboLabel(field) {
  const meta = COMBO_META[field];
  if (!meta.valueEl) return;
  meta.valueEl.textContent = state[field] || meta.empty;
  meta.valueEl.classList.toggle("filled", !!state[field]);
}

function setComboOptions(field, list, limit) {
  const meta = COMBO_META[field];
  let rows = list.slice(0, limit);
  if (field === "category") {
    rows = rows.slice().sort((a, b) =>
      (a.name === "其他") - (b.name === "其他") || b.count - a.count);
  }
  if (field === "company") {
    rows = rows.slice().sort((a, b) =>
      ((groupRank.get(a.group) ?? 99) - (groupRank.get(b.group) ?? 99))
      || (b.count - a.count));
  }
  meta.options = rows;
  updateComboLabel(field);
}

function optionHTML(field, value, label, count) {
  const selected = (state[field] || "") === value ? " selected" : "";
  return `<button type="button" class="combo-opt${selected}" data-value="${esc(value)}">
    <span>${esc(label)}</span>${count ? `<em>${count}</em>` : ""}
  </button>`;
}

function renderComboList(field) {
  const meta = COMBO_META[field];
  const q = meta.search.value.trim().toLowerCase();
  let rows = meta.options.filter((o) => !q || String(o.name).toLowerCase().includes(q));
  let html = "";
  if (!q) html += optionHTML(field, "", meta.empty, "");
  if (field === "company" && !q) {
    let last = "";
    rows.forEach((o) => {
      if (o.group && o.group !== last) {
        html += `<div class="combo-group">${esc(o.group)}</div>`;
        last = o.group;
      }
      html += optionHTML(field, o.name, o.name, fmt.format(o.count));
    });
  } else {
    rows.slice(0, 400).forEach((o) => {
      html += optionHTML(field, o.name, o.name, fmt.format(o.count));
    });
  }
  if (!rows.length) html = '<div class="combo-empty">没有匹配项</div>';
  meta.list.innerHTML = html;
}

/* ---------- facets ---------- */

async function loadFacets() {
  try {
    const resp = await fetch("/api/facets");
    if (!resp.ok) throw new Error("facets");
    facets = await resp.json();
    groupRank = new Map((facets.groups || []).map((g, i) => [g, i]));
    setComboOptions("company", facets.companies, 9999);
    setComboOptions("city", facets.cities, 300);
    setComboOptions("category", facets.categories, 300);
    $("stat-cities").textContent = fmt.format(facets.cities.length);
    renderRecruitTabs();
    renderHeroChips(facets.companies);
  } catch (e) {
    /* 侧栏与筛选保留旧数据 */
  }
}

function renderRecruitTabs() {
  const counts = facets.recruit_types || {};
  const all = Object.values(counts).reduce((sum, n) => sum + n, 0);
  document.querySelectorAll(".recruit-tab").forEach((el) => {
    const key = el.dataset.recruit;
    const n = key === "全部" ? all : (counts[key] || 0);
    el.innerHTML = `${key}<em>${fmt.format(n)}</em>`;
  });
}

function renderHeroChips(list) {
  $("hero-chips").innerHTML = list.slice().sort((a, b) =>
    b.count - a.count).slice(0, 8).map((c) =>
    `<button class="hero-chip" data-company="${esc(c.name)}">${esc(c.name)} <span class="muted">${fmt.format(c.count)}</span></button>`
  ).join("");
}

/* ---------- active filters ---------- */

function renderActiveFilters() {
  const box = $("active-filters");
  const active = FILTERS.filter(([key]) => state[key]);
  if (!active.length) {
    box.hidden = true;
    box.innerHTML = "";
    return;
  }
  box.hidden = false;
  box.innerHTML = active.map(([key, label]) =>
    `<span class="filter-chip">${label}：<b>${esc(state[key])}</b>
      <button type="button" data-clear="${key}" aria-label="移除${label}筛选">×</button>
    </span>`
  ).join("") + `<button type="button" class="filter-reset" data-clear="all">清空全部</button>`;
}

/* ---------- jobs ---------- */

function renderSkeleton(count = 5) {
  $("job-list").innerHTML = Array.from({ length: count }).map(() => `
    <div class="skeleton-card">
      <div class="sk-avatar"></div>
      <div>
        <div class="sk-line w60"></div>
        <div class="sk-line w40"></div>
        <div class="sk-line w85"></div>
      </div>
    </div>`).join("");
}

function metaHTML(job) {
  return [
    job.city ? metaItem("pin", job.city) : "",
    job.category ? metaItem("tag", job.category) : "",
    job.department ? metaItem("dept", job.department) : "",
  ].join("");
}

function renderJobs(items) {
  currentItems = items;
  const box = $("job-list");
  if (!items.length) {
    const hasFilter = FILTERS.some(([key]) => state[key]);
    box.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon"><svg viewBox="0 0 24 24" aria-hidden="true">${ICON.empty}</svg></div>
        <h4>没有找到匹配的职位</h4>
        <p>${hasFilter ? "试试减少筛选条件，或换一个关键词。" : "数据可能尚未同步，稍后再试或立即抓取。"}</p>
        ${hasFilter ? '<button class="btn btn-ghost" data-clear="all">清空筛选</button>' : '<button class="btn btn-primary" data-retry>重新加载</button>'}
      </div>`;
    return;
  }
  box.innerHTML = items.map((j, idx) => {
    const hue = hueOf(j.company);
    const snippet = oneLine(j.description || j.requirement);
    const badges = [
      j.recruit_type ? `<span class="badge-type">${esc(j.recruit_type)}</span>` : "",
      j.education ? `<span class="badge-req">🎓 ${esc(j.education)}</span>` : "",
      j.experience ? `<span class="badge-req">⏱ ${esc(j.experience)}</span>` : "",
    ].join("");
    return `
      <article class="job-card" data-idx="${idx}" tabindex="0" role="button"
        aria-label="${esc(j.company)} ${esc(j.title)}" style="--hue:${hue};animation-delay:${Math.min(idx * 22, 220)}ms">
        <div class="job-avatar">${esc(initialOf(j.company))}</div>
        <div class="job-main">
          <div class="job-head">
            <span class="job-company">${esc(j.company)}</span>
            <h3 class="job-title">${esc(j.title)}</h3>
            ${badges ? `<div class="job-badges">${badges}</div>` : ""}
          </div>
          <div class="job-meta">${metaHTML(j)}</div>
          ${snippet ? `<p class="job-snippet">${esc(snippet.slice(0, 150))}${snippet.length > 150 ? "…" : ""}</p>` : ""}
          <div class="job-foot">
            ${j.publish_time ? `<span>发布 ${esc(String(j.publish_time).slice(0, 16))}</span>` : "<span>发布时间未知</span>"}
            <span>抓取 ${esc(String(j.fetched_at || "").slice(5, 16))}</span>
            <span class="spacer"></span>
            <span class="job-cta">查看详情 →</span>
          </div>
        </div>
      </article>`;
  }).join("");
}

async function loadJobs() {
  const reqId = ++jobsReqId;
  const progress = $("list-progress");
  progress.hidden = false;

  const params = new URLSearchParams({
    keyword: state.keyword, company: state.company, city: state.city,
    category: state.category,
    recruit_type: state.recruit === "全部" ? "" : state.recruit,
    order: state.order,
    page: state.page, page_size: state.pageSize,
  });

  try {
    const resp = await fetch("/api/jobs?" + params);
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    const data = await resp.json();
    if (reqId !== jobsReqId) return;
    const pages = Math.max(1, Math.ceil(data.total / data.page_size));
    if (data.total > 0 && state.page > pages) {
      state.page = pages;
      return loadJobs();
    }
    state.total = data.total;
    renderJobs(data.items || []);
    renderPager(data.total, data.page, data.page_size);
    updateResultMeta(data.total, data.page, data.page_size);
    syncURL();
  } catch (e) {
    if (reqId !== jobsReqId) return;
    $("job-list").innerHTML = `
      <div class="empty-state">
        <div class="empty-icon"><svg viewBox="0 0 24 24" aria-hidden="true">${ICON.empty}</svg></div>
        <h4>加载失败</h4>
        <p>无法连接本地服务，请确认 <code>python main.py</code> 正在运行。</p>
        <button class="btn btn-primary" data-retry>重新加载</button>
      </div>`;
    $("result-meta").textContent = "加载失败";
  } finally {
    if (reqId === jobsReqId) progress.hidden = true;
  }
}

function updateResultMeta(total, page, pageSize) {
  const pages = Math.max(1, Math.ceil(total / pageSize));
  const filtered = FILTERS.some(([key]) => state[key]) || state.recruit !== "全部";
  $("result-meta").innerHTML = `共 <strong>${fmt.format(total)}</strong> 个职位　·　第 ${page} / ${pages} 页${filtered ? "（已筛选）" : ""}`;
}

function renderPager(total, page, pageSize) {
  const box = $("pager");
  const pages = Math.max(1, Math.ceil(total / pageSize));
  if (pages <= 1) {
    box.innerHTML = "";
    return;
  }
  const parts = [];
  const add = (label, target, disabled, active = false, cls = "") =>
    parts.push(`<button type="button" data-page="${target}" ${disabled ? "disabled" : ""} class="${active ? "active" : ""} ${cls}">${label}</button>`);

  let start = Math.max(2, page - 2);
  let end = Math.min(pages - 1, page + 2);
  if (page <= 3) { start = 2; end = Math.min(pages - 1, 5); }
  if (page >= pages - 2) { end = pages - 1; start = Math.max(2, pages - 4); }

  add("‹", page - 1, page <= 1);
  add("1", 1, false, page === 1);
  if (start > 2) parts.push('<span class="ellipsis">…</span>');
  for (let p = start; p <= end; p++) add(String(p), p, false, p === page);
  if (end < pages - 1) parts.push('<span class="ellipsis">…</span>');
  if (pages > 1) add(String(pages), pages, false, page === pages);
  add("›", page + 1, page >= pages);
  parts.push(`<span class="pager-info">第 ${page} / ${pages} 页</span>`);
  box.innerHTML = parts.join("");
}

/* ---------- modal ---------- */

function openJob(job) {
  if (!job) return;
  const hue = hueOf(job.company);
  const modal = $("modal-card");
  modal.style.setProperty("--hue", hue);

  const sections = [];
  if (job.description) {
    sections.push(`<div class="modal-section"><h4>岗位描述</h4><div class="modal-pre">${esc(job.description)}</div></div>`);
  }
  if (job.requirement) {
    sections.push(`<div class="modal-section"><h4>任职要求</h4><div class="modal-pre">${esc(job.requirement)}</div></div>`);
  }
  if (!sections.length) {
    sections.push('<div class="modal-section"><p class="modal-empty">该数据源未提供详细的岗位描述与任职要求，请前往官方页面查看。</p></div>');
  }

  $("modal-body").innerHTML = `
    <div class="modal-head">
      <div class="modal-avatar">${esc(initialOf(job.company))}</div>
      <div class="modal-title-wrap">
        <span class="modal-company">${esc(job.company)}</span>
        <h2 class="modal-title" id="modal-title">${esc(job.title)}</h2>
        <div class="modal-sub">
          ${job.recruit_type ? `<span class="badge-type">${esc(job.recruit_type)}</span>` : ""}
          ${job.education ? `<span class="badge-req">🎓 ${esc(job.education)}</span>` : ""}
          ${job.experience ? `<span class="badge-req">⏱ ${esc(job.experience)}</span>` : ""}
        </div>
      </div>
    </div>
    <div class="modal-body">
      <div class="modal-meta">${metaHTML(job)}</div>
      ${sections.join("")}
    </div>
    <div class="modal-foot">
      <span class="modal-hint">数据为抓取时快照，请以官方页面为准</span>
      <span class="spacer"></span>
      <button type="button" class="btn-copy" data-copy="${esc(job.url || "")}">
        <svg viewBox="0 0 24 24" aria-hidden="true">${ICON.copy}</svg>复制链接
      </button>
      ${job.url ? `<a class="btn-link" href="${esc(job.url)}" target="_blank" rel="noopener noreferrer">
        <svg viewBox="0 0 24 24" aria-hidden="true">${ICON.out}</svg>前往官方投递
      </a>` : ""}
    </div>`;

  lastFocus = document.activeElement;
  $("modal-mask").classList.remove("hidden");
  document.body.classList.add("no-scroll");
  modal.scrollTop = 0;
  $("modal-close").focus();
}

function closeModal() {
  $("modal-mask").classList.add("hidden");
  document.body.classList.remove("no-scroll");
  if (lastFocus && lastFocus.focus) lastFocus.focus();
}

async function copyText(text) {
  if (!text) { toast("该职位没有可复制的投递链接"); return; }
  try {
    await navigator.clipboard.writeText(text);
    toast("投递链接已复制");
  } catch (e) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); toast("投递链接已复制"); } catch (_) { toast("复制失败，请手动复制"); }
    document.body.removeChild(ta);
  }
}

/* ---------- stats / sources ---------- */

function setLive(mode, text) {
  const pill = $("live-pill");
  pill.classList.remove("crawling", "offline");
  if (mode === "crawling") pill.classList.add("crawling");
  if (mode === "offline") pill.classList.add("offline");
  $("live-text").textContent = text;
}

function renderSources() {
  const q = $("source-search").value.trim().toLowerCase();
  const rows = sourceRows
    .filter((s) => !q || String(s.company || "").toLowerCase().includes(q))
    .slice()
    .sort((a, b) =>
      ((b.total_jobs || 0) - (a.total_jobs || 0))
      || (a.ok === b.ok ? 0 : a.ok ? 1 : -1));

  if (!rows.length) {
    $("sources").innerHTML = '<div class="source"><span class="dot fail"></span><span class="name">没有匹配的数据源</span><span class="count"></span></div>';
    return;
  }
  $("sources").innerHTML = rows.map((s) => `
    <div class="source ${s.ok ? "ok" : "fail"}" title="${esc(s.message || "")}">
      <span class="dot"></span>
      <span class="name">${esc(s.company)}</span>
      <span class="count">${s.ok ? fmt.format(s.total_jobs) : "失败"}</span>
    </div>`).join("");
}

async function loadStats(silent = false) {
  try {
    const resp = await fetch("/api/stats");
    if (!resp.ok) throw new Error("stats");
    const data = await resp.json();
    statsData = data;
    const sources = data.sources || [];
    const okCount = sources.filter((s) => s.ok).length;
    const pct = sources.length ? Math.round((okCount / sources.length) * 100) : 0;

    $("stat-total").textContent = fmt.format(data.total);
    $("stat-sources").textContent = `${sources.length}`;
    $("stat-sources-foot").textContent = `${okCount}/${sources.length} 在线 · 官方招聘系统`;
    $("stat-update").textContent = data.last_update ? data.last_update.slice(11, 16) : "--:--";
    $("stat-update-foot").textContent = data.last_update ? data.last_update.slice(0, 10) : "等待首次抓取";

    $("source-summary").textContent = `${okCount}/${sources.length} 可用`;
    $("health-ring").style.setProperty("--pct", pct);
    $("health-pct").textContent = `${pct}%`;

    const busy = !!data.crawling;
    setLive(busy ? "crawling" : "online", busy ? "正在同步数据…" : "数据在线");
    $("btn-refresh").disabled = busy;
    $("refresh-text").textContent = busy ? "同步中…" : "立即同步";

    if (data.total) {
      $("hero-lede").textContent = `聚合 ${sources.length} 个官方招聘源、${fmt.format(data.total)} 个在招职位，实时去重、每 30 分钟自动更新。`;
    }

    sourceRows = sources;
    renderSources();
    return data;
  } catch (e) {
    if (!silent) setLive("offline", "服务未连接");
    return null;
  }
}

/* ---------- refresh ---------- */

async function triggerRefresh() {
  const btn = $("btn-refresh");
  btn.disabled = true;
  $("refresh-text").textContent = "同步中…";
  setLive("crawling", "正在同步数据…");
  try {
    const resp = await fetch("/api/refresh", { method: "POST" });
    const data = await resp.json();
    if (data.started === false) toast("已有一轮同步正在进行");
    else toast("已开始同步，完成后自动刷新");
  } catch (e) {
    toast("触发失败，请检查本地服务");
    btn.disabled = false;
    $("refresh-text").textContent = "立即同步";
    return;
  }
  await waitForCrawl();
}

async function waitForCrawl() {
  for (let i = 0; i < 60; i++) {
    await new Promise((r) => setTimeout(r, 2500));
    const data = await loadStats(true);
    if (data && !data.crawling) {
      await Promise.all([loadFacets(), loadJobs()]);
      toast("同步完成，数据已更新");
      return;
    }
  }
  toast("同步仍在进行，可稍后手动刷新");
}

/* ---------- events ---------- */

function applyFilter(key, value) {
  state[key] = value;
  state.page = 1;
  renderActiveFilters();
  syncControls();
  loadJobs();
}

function clearFilters() {
  FILTERS.forEach(([key]) => { state[key] = ""; });
  state.recruit = "社招";
  state.page = 1;
  syncControls();
  loadJobs();
}

function bindEvents() {
  $("keyword").addEventListener("input", debounce((e) => {
    state.keyword = e.target.value.trim();
    state.page = 1;
    renderActiveFilters();
    loadJobs();
  }, 320));

  $("recruit-tabs").addEventListener("click", (e) => {
    const tab = e.target.closest(".recruit-tab");
    if (!tab) return;
    state.recruit = tab.dataset.recruit;
    state.page = 1;
    syncControls();
    loadJobs();
  });

  $("sort-tabs").addEventListener("click", (e) => {
    const tab = e.target.closest(".sort-tab");
    if (!tab) return;
    state.order = tab.dataset.order;
    state.page = 1;
    document.querySelectorAll(".sort-tab").forEach((el) => el.classList.toggle("active", el === tab));
    loadJobs();
  });

  $("btn-clear").addEventListener("click", clearFilters);

  $("active-filters").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-clear]");
    if (!btn) return;
    const key = btn.dataset.clear;
    if (key === "all") clearFilters();
    else applyFilter(key, "");
  });

  $("job-list").addEventListener("click", (e) => {
    const retry = e.target.closest("[data-retry]");
    if (retry) { loadJobs(); return; }
    const clear = e.target.closest("[data-clear]");
    if (clear) { clearFilters(); return; }
    const card = e.target.closest(".job-card");
    if (!card) return;
    openJob(currentItems[Number(card.dataset.idx)]);
  });

  $("job-list").addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    const card = e.target.closest(".job-card");
    if (!card) return;
    e.preventDefault();
    openJob(currentItems[Number(card.dataset.idx)]);
  });

  $("pager").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-page]");
    if (!btn || btn.disabled) return;
    const p = Number(btn.dataset.page);
    const pages = Math.max(1, Math.ceil(state.total / state.pageSize));
    if (p < 1 || p > pages) return;
    state.page = p;
    loadJobs();
    document.querySelector(".list-head").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  $("hero-chips").addEventListener("click", (e) => {
    const chip = e.target.closest("[data-company]");
    if (!chip) return;
    applyFilter("company", chip.dataset.company);
    document.querySelector(".toolbar-panel").scrollIntoView({ behavior: "smooth", block: "start" });
  });

  $("source-search").addEventListener("input", debounce(renderSources, 150));

  $("btn-refresh").addEventListener("click", triggerRefresh);

  $("modal-close").addEventListener("click", closeModal);
  $("modal-mask").addEventListener("click", (e) => {
    if (e.target === $("modal-mask")) closeModal();
  });
  $("modal-body").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-copy]");
    if (btn) copyText(btn.dataset.copy);
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !$("modal-mask").classList.contains("hidden")) {
      closeModal();
      return;
    }
    const tag = (document.activeElement && document.activeElement.tagName) || "";
    if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(tag)) {
      e.preventDefault();
      $("keyword").focus();
    }
  });

  window.addEventListener("popstate", () => {
    readURL();
    syncControls();
    loadJobs();
  });
}

/* ---------- boot ---------- */

setupCombos();
readURL();
syncControls();
renderSkeleton();
bindEvents();
loadFacets();
loadStats();
loadJobs();

setInterval(() => loadStats(true), 15000);
setInterval(() => { loadFacets(); loadJobs(); }, 300000);
