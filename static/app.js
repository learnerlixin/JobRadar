const state = {
  keyword: "",
  company: "",
  city: "",
  category: "",
  order: "publish",
  page: 1,
  pageSize: 20,
  total: 0,
};

const $ = (id) => document.getElementById(id);

function esc(s) {
  return String(s || "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

async function loadJobs() {
  const params = new URLSearchParams({
    keyword: state.keyword, company: state.company, city: state.city,
    category: state.category, order: state.order,
    page: state.page, page_size: state.pageSize,
  });
  const resp = await fetch("/api/jobs?" + params);
  const data = await resp.json();
  state.total = data.total;
  $("total-badge").textContent = `共 ${data.total} 个职位`;
  renderJobs(data.items);
  renderPager();
}

function renderJobs(items) {
  const box = $("job-list");
  if (!items.length) {
    box.innerHTML = '<div class="empty">暂无匹配的职位，试试调整筛选条件，或点击右上角「立即抓取」</div>';
    return;
  }
  box.innerHTML = items.map((j) => `
    <div class="card" data-id="${esc(j.source)}:${esc(j.job_id)}">
      <div class="card-top">
        <span class="company ${j.source}">${esc(j.company)}</span>
        <span class="title">${esc(j.title)}</span>
        ${j.education ? `<span class="req-badge">🎓 ${esc(j.education)}</span>` : ""}
        ${j.experience ? `<span class="req-badge">⏳ ${esc(j.experience)}</span>` : ""}
      </div>
      <div class="meta">
        ${j.city ? `<span>📍 ${esc(j.city)}</span>` : ""}
        ${j.category ? `<span>🏷️ ${esc(j.category)}</span>` : ""}
        ${j.department ? `<span>🏢 ${esc(j.department)}</span>` : ""}
      </div>
      <div class="snippet">${esc((j.description || j.requirement || "").slice(0, 120))}…</div>
      <div class="card-bottom">
        ${j.publish_time ? `<span class="time">发布：${esc(j.publish_time)}</span>` : '<span class="time"></span>'}
        <span class="time muted">抓取：${esc(j.fetched_at)}</span>
      </div>
    </div>`).join("");
  box.querySelectorAll(".card").forEach((el) => {
    el.addEventListener("click", () => {
      const [source, jobId] = el.dataset.id.split(/:(.+)/);
      const job = items.find((j) => j.source === source && j.job_id === jobId);
      if (job) openModal(job);
    });
  });
}

function renderPager() {
  const pages = Math.ceil(state.total / state.pageSize);
  const box = $("pager");
  if (pages <= 1) { box.innerHTML = ""; return; }
  const btn = (label, page, disabled, active) =>
    `<button data-page="${page}" ${disabled ? "disabled" : ""} class="${active ? "active" : ""}">${label}</button>`;
  let html = btn("‹", state.page - 1, state.page <= 1, false);
  for (let p = 1; p <= pages; p++) {
    if (pages > 12 && Math.abs(p - state.page) > 4 && p !== 1 && p !== pages) {
      if (p === 2 || p === pages - 1) html += `<span class="muted">…</span>`;
      continue;
    }
    html += btn(p, p, false, p === state.page);
  }
  html += btn("›", state.page + 1, state.page >= pages, false);
  box.innerHTML = html;
  box.querySelectorAll("button[data-page]").forEach((el) => {
    el.addEventListener("click", () => {
      const p = Number(el.dataset.page);
      if (p >= 1 && p <= pages) {
        state.page = p;
        loadJobs();
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
  });
}

function openModal(job) {
  const body = $("modal-body");
  body.innerHTML = `
    <div class="modal-head">
      <span class="company ${job.source}">${esc(job.company)}</span>
      <h2>${esc(job.title)}</h2>
    </div>
    <div class="meta">
      ${job.city ? `<span>📍 ${esc(job.city)}</span>` : ""}
      ${job.category ? `<span>🏷️ ${esc(job.category)}</span>` : ""}
      ${job.department ? `<span>🏢 ${esc(job.department)}</span>` : ""}
      ${job.publish_time ? `<span>🕒 ${esc(job.publish_time)}</span>` : ""}
    </div>
    ${job.description ? `<h4>岗位描述</h4><pre>${esc(job.description)}</pre>` : ""}
    ${job.requirement ? `<h4>任职要求</h4><pre>${esc(job.requirement)}</pre>` : ""}
    <a class="origin-link" href="${esc(job.url)}" target="_blank" rel="noopener">查看原文 &amp; 投递 →</a>`;
  $("modal-mask").classList.remove("hidden");
}

async function loadFacets() {
  const resp = await fetch("/api/facets");
  const data = await resp.json();
  const fill = (id, list, label) => {
    const sel = $(id);
    const cur = sel.value;
    sel.innerHTML = `<option value="">${label}</option>` +
      list.map((f) => `<option value="${esc(f.name)}">${esc(f.name)} (${f.count})</option>`).join("");
    sel.value = cur;
  };
  fill("sel-company", data.companies, "全部公司");
  fill("sel-city", data.cities.slice(0, 40), "全部城市");
  fill("sel-category", data.categories.slice(0, 40), "全部类别");
}

async function loadStats() {
  const resp = await fetch("/api/stats");
  const data = await resp.json();
  $("last-update").textContent = data.last_update ? `最近更新：${data.last_update}` : "尚未抓取";
  $("btn-refresh").disabled = data.crawling;
  $("btn-refresh").textContent = data.crawling ? "抓取中…" : "立即抓取";
  const sources = data.sources || [];
  const okCount = sources.filter((s) => s.ok).length;
  $("source-summary").textContent = `${okCount}/${sources.length} 可用`;
  $("sources").innerHTML = sources.map((s) => `
    <div class="source ${s.ok ? "ok" : "fail"}" title="${esc(s.message || "")}">
      <span class="dot"></span>
      <span class="name">${esc(s.company)}</span>
      <span class="count">${s.ok ? `${s.total_jobs} 个职位` : "抓取失败"}</span>
      <span class="time muted">${esc((s.last_run || "").slice(5, 16))}</span>
    </div>`).join("");
}

let searchTimer = null;
$("keyword").addEventListener("input", (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    state.keyword = e.target.value.trim();
    state.page = 1;
    loadJobs();
  }, 350);
});
["sel-company", "sel-city", "sel-category", "sel-order"].forEach((id) => {
  $(id).addEventListener("change", (e) => {
    state[id.replace("sel-", "")] = e.target.value;
    state.page = 1;
    loadJobs();
  });
});
$("btn-refresh").addEventListener("click", async () => {
  await fetch("/api/refresh", { method: "POST" });
  loadStats();
  setTimeout(() => { loadStats(); loadFacets(); loadJobs(); }, 8000);
});
$("modal-close").addEventListener("click", () => $("modal-mask").classList.add("hidden"));
$("modal-mask").addEventListener("click", (e) => {
  if (e.target === $("modal-mask")) $("modal-mask").classList.add("hidden");
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") $("modal-mask").classList.add("hidden");
});

loadJobs();
loadFacets();
loadStats();
setInterval(loadStats, 15000);
setInterval(() => { loadFacets(); loadJobs(); }, 300000);
