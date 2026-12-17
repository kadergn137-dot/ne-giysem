(() => {
  const $ = s => document.querySelector(s);
  const all = s => document.querySelectorAll(s);
  const key = 'ne-giysem-panolar';
  const details = $('#detay');
  const panel = $('#kombin-detay');
  let timer;
  function notify(text) {
    clearTimeout(timer);
    $('.toast').textContent = text;
    timer = setTimeout(() => $('.toast').textContent = '', 2300);
  }
  function saved() {
    if(globalThis.studio13?.store)return studio13.store.read().saved;
    try {
      const data = JSON.parse(localStorage.getItem(key) || '[]');
      return data.filter(x => Array.isArray(x?.ids) && x.ids.every(Number.isInteger));
    } catch { return []; }
  }
  const ids = figure => [...figure.querySelectorAll('[data-uid]')].map(el => Number(el.dataset.uid));
  const voteKey = 'ne-giysem-oylar';
  const identity = values => [...values].sort((a,b) => a-b).join('-');
  const voteId = figure => identity(ids(figure));
  function votes() {
    try {
      const data = JSON.parse(localStorage.getItem(voteKey) || '[]');
      return data.filter(x => typeof x === 'string' && /^[pn]\d{1,5}(-\d{1,5}){0,11}$/.test(x)).slice(0,24);
    } catch { return []; }
  }
  function syncVotes() {
    const data = votes();
    const reset = $('#oy-sil');
    if (reset) reset.hidden = !data.length;
    // İlk sayfa yüklemesinde de çalışması için son 24 oyu aynı siteye ilet.
    try {
      document.cookie = 'ng_oy=' + data.join('.') + '; Path=/; SameSite=Strict; Max-Age=' +
        (data.length ? 2592000 : 0) + (location.protocol === 'https:' ? '; Secure' : '');
    } catch {}
    all('figure [data-oy]').forEach(b => {
      const active = data.includes(b.dataset.oy + voteId(b.closest('figure')));
      b.setAttribute('aria-pressed', String(active));
    });
  }
  function vote(b) {
    const id = voteId(b.closest('figure'));
    const current = votes(), next = current.filter(x => x.slice(1) !== id);
    const value = b.dataset.oy + id;
    const remove = current.includes(value);
    if (!remove) next.unshift(value);
    try { localStorage.setItem(voteKey, JSON.stringify(next.slice(0,24))); }
    catch { return notify('Tercih bu tarayıcıya kaydedilemedi.'); }
    syncVotes();
    notify(remove ? 'Oy geri alındı.' : 'Tercihin kaydedildi.');
  }
  function mark() {
    syncVotes();
    if(globalThis.studio13?.store)return studio13.mark();
    const keys = new Set(saved().map(o => identity(o.ids)));
    all('figure .bookmark').forEach(b => {
      const on = keys.has(voteId(b.closest('figure')));
      b.classList.toggle('marked', on);
      b.setAttribute('aria-pressed', on);
      b.title = on ? 'Kaydedilenlerden çıkar' : 'Kaydet';
      b.setAttribute('aria-label', b.title);
    });
  }
  async function favorites() {
    if(globalThis.studio13)return studio13.home();
    const box = $('#favoriler'), list = saved();
    box.replaceChildren();
    if (!list.length) {
      const empty = document.createElement('p');
      empty.textContent = 'Henüz kombin kaydetmedin.';
      box.append(empty);
      return;
    }
    try {
      const response = await fetch('/kayitlar' + location.search, {
        method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(list)
      });
      if (!response.ok) throw Error();
      const html = await response.text();
      if (JSON.stringify(list) !== JSON.stringify(saved())) return;
      // Yalnızca Flask şablonundan gelen, katalogda doğrulanmış kartlar.
      box.innerHTML = html;
      mark();
    } catch { box.textContent = 'Kayıtlar açılamadı. Lütfen tekrar dene.'; }
  }
  function toggle(b) {
    if(globalThis.studio13)return studio13.bookmark(b);
    const figure = b.closest('figure'), values = ids(figure);
    const list = saved();
    const index = list.findIndex(x => identity(x.ids) === identity(values));
    if (index !== -1) list.splice(index,1);
    else {
      if (list.length >= 100) return notify('En fazla 100 kombin kaydedebilirsin.');
      list.unshift({ids:values, ad:figure.querySelector('strong').textContent});
    }
    try { localStorage.setItem(key, JSON.stringify(list)); }
    catch { return notify('Tarayıcıya kaydedilemedi.'); }
    mark();
    if (b.closest('#favoriler')) favorites();
    notify(index === -1 ? 'Kombin kaydedildi' : 'Kayıt kaldırıldı');
  }
  function openProduct(b) {
    const data = b.dataset, img = details.querySelector('img');
    img.src = b.querySelector('img').src;
    img.alt = data.ad;
    details.querySelector('h2').textContent = data.ad;
    const list = details.querySelector('dl');
    list.replaceChildren();
    for (const [name,value] of Object.entries({'Renk':data.renk,'Model':data.model,'Kesim':data.kesim,'Malzeme':data.malzeme,'Stiller':data.stiller})) {
      if (!value) continue;
      const term = document.createElement('dt'), text = document.createElement('dd');
      term.textContent = name;
      text.textContent = value;
      list.append(term,text);
    }
    details.dispatchEvent(new CustomEvent('dolap-urun',{detail:Number(data.uid)}));
    details.showModal();
  }
  function openBoard(figure) {
    panel.querySelector('h2').textContent = figure.querySelector('strong').textContent;
    const box = panel.querySelector('.icerik');
    box.replaceChildren(figure.querySelector('.duzen').cloneNode(true));
    const list = document.createElement('div');
    list.className = 'parts';
    figure.querySelectorAll('[data-uid]').forEach(b => {
      const link = b.cloneNode(true);
      link.className = '';
      const thumb = document.createElement('span');
      thumb.append(link.querySelector('img'));
      link.replaceChildren(thumb,b.dataset.ad);
      list.append(link);
    });
    box.append(list);
    panel.showModal();
    panel.scrollTop = 0;
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) {
      const board = e.target.closest('figure .duzen');
      if (board) openBoard(board.closest('figure'));
      return;
    }
    if (b.matches('[data-konum]')) {
      $('#konum').showModal();
      $('#konum input[name=sehir]').select();
    }
    if (b.matches('.close')) b.closest('dialog').close();
    if (b.id === 'oy-sil') {
      try { localStorage.removeItem(voteKey); }
      catch { return notify('Geçmiş temizlenemedi.'); }
      syncVotes();
      notify('Beğeni geçmişin temizlendi. Kaydettiğin kombinler korundu.');
    }
    if (b.matches('[data-oy]')) vote(b);
    if (b.matches('.bookmark')) toggle(b);
    if (b.matches('.bookmark,[data-oy],#oy-sil')) document.dispatchEvent(new Event('tercih-degisti'));
    if (b.matches('.incele')) openBoard(b.closest('figure'));
    if (b.matches('[data-uid]')) openProduct(b);
    if (b.matches('.load')) {
      const cards = [...all('#akispano article[hidden]')];
      cards.slice(0,6).forEach(el => el.hidden = false);
      if (cards.length <= 6) b.hidden = true;
      cards[0]?.querySelector('button').focus();
    }
  });
  if (!$('#akis')) return;
  document.addEventListener('kesfet-render', mark);
  document.addEventListener('kesfet-list', e => {
    e.detail.kayit = saved();
    e.detail.oy = votes().filter(x => x.startsWith('p')).map(x => ({ids:x.slice(1).split('-').map(Number)}));
  });
  $('#tercihler').onchange = e => e.currentTarget.requestSubmit();
  const guide = $('#stil-sec');
  guide.onchange = () => all('[data-guide]').forEach(section => {
    section.hidden = !!guide.value && guide.value !== section.dataset.guide;
  });
  guide.onchange();
  function page() {
    const hash = location.hash || '#akis';
    const links = [...all('nav a')];
    const target = links.find(a => a.hash === hash) || links[0];
    links.forEach(a => {
      const active = a === target;
      a.classList.toggle('active', active);
      if (active) a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
      $(a.hash).hidden = !active;
    });
    if (target.hash === '#kayitlar') favorites();
    if (target.hash === '#dolap-panel') listeyiGoster();
    if (target.hash === '#akis') {
      const chip = $('.chips :checked');
      if (chip) $('.chips').scrollLeft = chip.parentElement.offsetLeft - $('.chips').offsetLeft;
    }
    window.scrollTo(0,0);
  }
  window.addEventListener('hashchange',page);
  window.addEventListener('storage', e => {
    if (e.key === voteKey || e.key === null) syncVotes();
    if (e.key === key) {
      mark();
      if (location.hash === '#kayitlar') favorites();
    }
  });
  mark();
  page();
})();