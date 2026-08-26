const PortfolioContent = (() => {
  const typeLabels = {
    maps: 'GIS Portfolio', projects: 'Project', tools: 'Digital Tool', reports: 'Study Report',
    articles: 'Article', training: 'Training', publications: 'Publication'
  };

  let cache;
  async function getData() {
    if (!cache) {
      const [indexRes, siteRes] = await Promise.all([
        fetch('assets/data/content-index.json'),
        fetch('assets/data/site.json')
      ]);
      cache = { index: await indexRes.json(), site: await siteRes.json() };
    }
    return cache;
  }

  function esc(s='') {
    return String(s).replace(/[&<>'"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
  }

  function card(item) {
    const img = item.image ? `<div class="media"><img src="${esc(item.image)}" alt="${esc(item.title)}" loading="lazy"><span class="type-chip">${esc(typeLabels[item.type] || item.type)}</span></div>` : '';
    const tags = (item.tags || []).slice(0,3).map(t => `<span class="tag">${esc(t)}</span>`).join('');
    const meta = [item.category, item.year].filter(Boolean).join(' • ');
    return `<a class="work-card" href="${esc(item.url)}">
      ${img}
      <div class="body">
        <span class="meta">${esc(meta)}</span>
        <h3>${esc(item.title)}</h3>
        <p>${esc(item.summary || '')}</p>
        ${tags ? `<div class="tag-row">${tags}</div>` : ''}
        <span class="card-link">View work →</span>
      </div>
    </a>`;
  }

  async function renderFeatured(selector, options={}) {
    const el = document.querySelector(selector);
    if (!el) return;
    const { index } = await getData();
    let items = index.items.filter(i => i.featured);
    if (options.types) items = items.filter(i => options.types.includes(i.type));
    if (options.excludeTypes) items = items.filter(i => !options.excludeTypes.includes(i.type));
    if (options.limit) items = items.slice(0, options.limit);
    el.innerHTML = items.map(card).join('');
  }

  async function renderStats(selector) {
    const el = document.querySelector(selector);
    if (!el) return;
    const { site } = await getData();
    el.innerHTML = site.stats.map(s => `<div class="stat"><strong>${esc(s.value)}</strong><span>${esc(s.label)}</span></div>`).join('');
  }

  async function renderChipList(selector, key) {
    const el = document.querySelector(selector);
    if (!el) return;
    const { site } = await getData();
    el.innerHTML = (site[key] || []).map(x => `<span>${esc(x)}</span>`).join('');
  }

  async function setupArchive({grid, count, types, filters, search}) {
    const gridEl = document.querySelector(grid);
    if (!gridEl) return;
    const countEl = document.querySelector(count);
    const filterEl = document.querySelector(filters);
    const searchEl = document.querySelector(search);
    const { index } = await getData();
    const all = index.items.filter(i => !types || types.includes(i.type));
    const categories = [...new Set(all.map(i => i.category).filter(Boolean))].sort();
    let active = 'All';

    if (filterEl) {
      filterEl.innerHTML = ['All', ...categories].map(c => `<button class="filter-button${c==='All'?' active':''}" data-filter="${esc(c)}">${esc(c)}</button>`).join('');
      filterEl.addEventListener('click', e => {
        const btn = e.target.closest('[data-filter]');
        if (!btn) return;
        active = btn.dataset.filter;
        filterEl.querySelectorAll('.filter-button').forEach(b => b.classList.toggle('active', b === btn));
        draw();
      });
    }

    function draw() {
      const q = (searchEl?.value || '').trim().toLowerCase();
      const filtered = all.filter(i => {
        const categoryOK = active === 'All' || i.category === active;
        const hay = [i.title, i.summary, i.category, i.year, ...(i.tags||[]), ...(i.tools||[])].join(' ').toLowerCase();
        return categoryOK && (!q || hay.includes(q));
      });
      if (countEl) countEl.textContent = `${filtered.length} item${filtered.length === 1 ? '' : 's'}`;
      gridEl.innerHTML = filtered.length ? filtered.map(card).join('') : '<div class="empty-state">No matching items. Try another search or category.</div>';
    }
    searchEl?.addEventListener('input', draw);
    draw();
  }

  return { getData, card, renderFeatured, renderStats, renderChipList, setupArchive };
})();
