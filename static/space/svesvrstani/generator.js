// Svesvrstani: biranje parametara na stranici generatora.
// Grupe se otvaraju jedna po jedna, parametri su oznake, a izabrani dobijaju klizač.
// Klizači su obični <input type="range" name="..." data-input-type="...">, pa ih
// flaglabs.js čita kao i ranije kad se klikne "Generiši!".
document.addEventListener('DOMContentLoaded', () => {
    const MAX = 10;
    const $ = (i) => document.getElementById(i);
    if (!$('gen-groups') || typeof flagMappings === 'undefined') return;

    const T = Object.assign({
        chosen: 'Izabrano', of: 'od', empty: '', limit: '', adjust: '', low: 'malo', high: 'potpuno', neutral: 'neutralno', none: '', remove: 'Ukloni'
    }, typeof genText === 'undefined' ? {} : genText);

    const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[c]);
    const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

    // parametri iz flag_mappings, poređani po grupi i redosledu
    const P = Object.keys(flagMappings).map((k) => {
        const m = flagMappings[k];
        return {k, l: m.label, t: m.type === 'bipolar' ? 'b' : 'u', g: m.group || '', gl: m.group_label || '', go: m.group_order ?? 99, o: m.order || 0};
    }).sort((a, b) => a.go - b.go || a.o - b.o);
    const G = [];
    for (const p of P) if (!G.find((g) => g.k === p.g)) G.push({k: p.g, l: p.gl});
    const byK = (k) => P.find((p) => p.k === k);
    const sides = (p) => {
        const i = p.l.indexOf('/');
        return i < 0 ? ['', p.l] : [p.l.slice(0, i), p.l.slice(i + 1)];
    };

    let open = G.length ? G[0].k : null, sel = [];       // sel: [{k, v}]

    // --- oznake po grupama ---
    $('gen-groups').innerHTML = G.map((g) => {
        const ps = P.filter((p) => p.g === g.k);
        const tags = ps.map((p) => {
            if (p.t === 'b') {
                const [a, b] = sides(p);
                return `<span class="gen-pair" data-s="${esc(p.l.toLowerCase())}">` +
                    `<button type="button" class="gen-tag" data-k="${esc(p.k)}" data-v="-0.6">${esc(cap(a || '−'))}</button>` +
                    `<button type="button" class="gen-tag" data-k="${esc(p.k)}" data-v="0.6">${esc(cap(b))}</button></span>`;
            }
            return `<button type="button" class="gen-tag" data-k="${esc(p.k)}" data-v="0.8" data-s="${esc(p.l.toLowerCase())}">${esc(p.l)}</button>`;
        }).join('');
        return `<div class="gen-grp" data-g="${esc(g.k)}"><h3><button type="button" aria-expanded="false">` +
            `<span>${esc(g.l)}</span><span class="gen-cnt"></span><span class="gen-all">${ps.length}</span><span class="gen-chev" aria-hidden="true"></span>` +
            `</button></h3><div class="gen-body"><div><div class="gen-tags">${tags}</div></div></div></div>`;
    }).join('');

    // --- izabrani parametri sa klizačima ---
    const now = (p, v) => {
        const [a, b] = sides(p);
        return v < 0 ? cap(a) : v > 0 ? cap(b) : T.neutral;
    };
    const rowsHtml = () => sel.map(({k, v}) => {
        const p = byK(k), type = p.t === 'b' ? 'bipolar' : 'unipolar';
        const [a, b] = sides(p);
        const range = p.t === 'b'
            ? `<input type="range" name="${esc(k)}" data-input-type="${type}" min="-1" max="1" step="0.2" value="${v}" aria-label="${esc(p.l)}">`
            : `<input type="range" name="${esc(k)}" data-input-type="${type}" min="0" max="1" step="0.1" value="${v}" aria-label="${esc(p.l)}">`;
        const name = p.t === 'b' ? `${esc(now(p, v))}<small>${esc(p.l)}</small>` : esc(p.l);
        const ends = p.t === 'b' ? `<span>${esc(cap(a))}</span><span>${esc(cap(b))}</span>` : `<span>${esc(T.low)}</span><span>${esc(T.high)}</span>`;
        return `<div class="gen-row" data-k="${esc(k)}"><div class="gen-nm">${name}</div>${range}<div class="gen-ends">${ends}</div>` +
            `<button type="button" class="gen-rm" aria-label="${esc(T.remove)} ${esc(p.l)}">×</button></div>`;
    }).join('');

    const fill = (r) => {
        const lo = +r.min, hi = +r.max, pct = (x) => ((x - lo) / (hi - lo)) * 100;
        const z = pct(Math.max(lo, 0)), v = pct(+r.value);
        r.style.setProperty('--a', Math.min(z, v) + '%');
        r.style.setProperty('--b', Math.max(z, v) + '%');
    };

    let trayVisible = true;
    const peek = () => { $('gen-peek').style.display = sel.length && !trayVisible ? 'block' : 'none'; };

    function sync(flashK) {
        $('gen-rows').innerHTML = rowsHtml();
        for (const r of $('gen-rows').querySelectorAll('input[type=range]')) fill(r);
        $('gen-cnt').textContent = `${sel.length} ${T.of} ${MAX}`;
        $('gen-empty').style.display = sel.length ? 'none' : 'block';
        const full = sel.length >= MAX;
        $('gen-limit').style.display = full ? 'block' : 'none';
        for (const t of document.querySelectorAll('.gen-tag')) {
            const s = sel.find((x) => x.k === t.dataset.k);
            const on = !!s && s.v !== 0 && Math.sign(s.v) === Math.sign(+t.dataset.v);
            t.classList.toggle('on', on);
            t.setAttribute('aria-pressed', on ? 'true' : 'false');
            t.disabled = full && !s;
        }
        for (const g of document.querySelectorAll('.gen-grp')) {
            const n = sel.filter((x) => byK(x.k).g === g.dataset.g).length;
            g.querySelector('.gen-cnt').textContent = n || '';
        }
        $('gen-peekN').textContent = `${T.chosen} ${sel.length} ${T.of} ${MAX}`;
        $('gen-peekL').textContent = sel.map(({k, v}) => { const p = byK(k); return p.t === 'b' ? now(p, v) : p.l; }).join(', ');
        peek();
        if (flashK) {
            const r = document.querySelector(`.gen-row[data-k="${CSS.escape(flashK)}"]`);
            if (r) r.classList.add('flash');
        }
    }

    function setOpen(gk) {
        open = gk;
        for (const g of document.querySelectorAll('.gen-grp')) {
            const o = g.dataset.g === gk;
            g.classList.toggle('open', o);
            g.querySelector('h3 button').setAttribute('aria-expanded', o ? 'true' : 'false');
        }
    }

    function filter() {
        const q = $('gen-q').value.trim().toLowerCase();
        $('gen-qx').style.display = q ? 'block' : 'none';
        let any = false;
        for (const g of document.querySelectorAll('.gen-grp')) {
            let hit = 0;
            for (const t of g.querySelectorAll('.gen-tags > *')) {
                const m = !q || t.dataset.s.includes(q);
                t.classList.toggle('hide', !m);
                hit += m;
            }
            g.classList.toggle('hide', !!q && !hit);
            g.classList.toggle('open', q ? hit > 0 : g.dataset.g === open);
            any = any || hit > 0;
        }
        $('gen-none').style.display = q && !any ? 'block' : 'none';
    }

    // --- događaji ---
    $('gen-groups').addEventListener('click', (e) => {
        const h = e.target.closest('h3 button');
        if (h) {
            const gk = h.closest('.gen-grp').dataset.g;
            setOpen(open === gk ? null : gk);
            return;
        }
        const t = e.target.closest('.gen-tag');
        if (!t || t.disabled) return;
        const k = t.dataset.k, v = +t.dataset.v, i = sel.findIndex((x) => x.k === k);
        if (i >= 0 && Math.sign(sel[i].v) === Math.sign(v)) { sel.splice(i, 1); sync(); return; }   // drugi klik skida izbor
        if (i >= 0) sel[i].v = v;
        else if (sel.length < MAX) sel.push({k, v});
        else return;
        sync(k);
    });

    $('gen-rows').addEventListener('input', (e) => {
        if (e.target.type !== 'range') return;
        const row = e.target.closest('.gen-row'), k = row.dataset.k, s = sel.find((x) => x.k === k), p = byK(k);
        s.v = +e.target.value;
        fill(e.target);
        if (p.t === 'b') {
            row.querySelector('.gen-nm').firstChild.textContent = now(p, s.v);
            for (const t of document.querySelectorAll(`.gen-tag[data-k="${CSS.escape(k)}"]`)) {
                t.classList.toggle('on', s.v !== 0 && Math.sign(s.v) === Math.sign(+t.dataset.v));
            }
        }
        $('gen-peekL').textContent = sel.map(({k: kk, v}) => { const pp = byK(kk); return pp.t === 'b' ? now(pp, v) : pp.l; }).join(', ');
    });

    $('gen-rows').addEventListener('click', (e) => {
        const b = e.target.closest('.gen-rm');
        if (!b) return;
        const k = b.closest('.gen-row').dataset.k;
        sel = sel.filter((x) => x.k !== k);
        sync();
    });

    if ('IntersectionObserver' in window) {
        const io = new IntersectionObserver((en) => { trayVisible = en[0].isIntersecting; peek(); }, {root: $('gen-mid'), threshold: 0.15});
        io.observe($('gen-chosen'));
    }
    $('gen-peek').addEventListener('click', () => {
        const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        $('gen-mid').scrollTo({top: 0, behavior: smooth ? 'smooth' : 'auto'});
        if (window.matchMedia('(max-width: 769px)').matches) $('gen-chosen').scrollIntoView({behavior: smooth ? 'smooth' : 'auto', block: 'start'});
    });
    $('gen-q').addEventListener('input', filter);
    $('gen-qx').addEventListener('click', () => { $('gen-q').value = ''; filter(); $('gen-q').focus(); });

    setOpen(open);
    sync();

    // prve zastave odmah pri otvaranju stranice (flaglabs.js je već vezao "Generiši!")
    setTimeout(() => { const go = $('go'); if (go && !$('flags').children.length) go.click(); }, 0);
});
