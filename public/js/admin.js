// PROVE Commissioning — customer requests admin view (reads /api/enquiries with the admin key)
(function () {
  var KEY = 'prove-admin-key';
  var tokenEl = document.getElementById('token');
  var listEl = document.getElementById('list');
  var msg = document.getElementById('admin-msg');
  var rows = [];
  var LABELS = { new: 'New', contacted: 'Contacted', proposal: 'Proposal sent', won: 'Won', closed: 'Closed' };

  function token() { return sessionStorage.getItem(KEY) || ''; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function when(iso) { try { return new Date(iso).toLocaleString('en-CA', { dateStyle: 'medium', timeStyle: 'short' }); } catch (e) { return iso; } }

  function api(path, opts) {
    opts = opts || {};
    opts.headers = Object.assign({ authorization: 'Bearer ' + token(), 'content-type': 'application/json' }, opts.headers || {});
    return fetch(path, opts).then(function (r) {
      if (r.status === 401) { sessionStorage.removeItem(KEY); throw new Error('Admin key not accepted.'); }
      return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'Request failed'); return j; });
    });
  }

  function render() {
    document.getElementById('count').textContent = rows.length + ' request' + (rows.length === 1 ? '' : 's');
    if (!rows.length) { listEl.innerHTML = '<p>No requests yet.</p>'; return; }
    listEl.innerHTML = rows.map(function (r) {
      var opts = Object.keys(LABELS).map(function (k) { return '<option value="' + k + '"' + (k === r.status ? ' selected' : '') + '>' + LABELS[k] + '</option>'; }).join('');
      return '<article class="enq" data-status="' + esc(r.status) + '" data-id="' + r.id + '">' +
        '<header><div><h3>' + esc(r.name) + (r.company ? ' · ' + esc(r.company) : '') + '</h3>' +
        '<div class="meta"><a href="mailto:' + esc(r.email) + '">' + esc(r.email) + '</a>' + (r.phone ? ' · ' + esc(r.phone) : '') + '</div></div>' +
        '<div class="meta"><span class="pill">' + esc(LABELS[r.status] || r.status) + '</span> &nbsp;#' + r.id + ' · ' + esc(when(r.created_at)) + '</div></header>' +
        '<div class="meta">' + [r.stage, r.building_type, r.location].filter(Boolean).map(esc).join(' · ') + '</div>' +
        '<div class="msg">' + esc(r.message) + '</div>' +
        '<div class="ctrl"><select aria-label="Status">' + opts + '</select>' +
        '<textarea aria-label="Internal notes" placeholder="Internal notes">' + esc(r.notes) + '</textarea>' +
        '<button class="btn outline save">Save</button></div></article>';
    }).join('');
  }

  function load() {
    msg.textContent = 'Loading…';
    var f = document.getElementById('filter').value;
    api('/api/enquiries' + (f ? '?status=' + encodeURIComponent(f) : '')).then(function (j) {
      rows = j.enquiries || [];
      document.getElementById('login').hidden = true;
      document.getElementById('filters').hidden = false;
      msg.textContent = '';
      render();
    }).catch(function (e) { msg.textContent = e.message; document.getElementById('login').hidden = false; });
  }

  document.getElementById('load').addEventListener('click', function () {
    sessionStorage.setItem(KEY, tokenEl.value.trim());
    load();
  });
  tokenEl.addEventListener('keydown', function (e) { if (e.key === 'Enter') document.getElementById('load').click(); });
  document.getElementById('refresh').addEventListener('click', load);
  document.getElementById('filter').addEventListener('change', load);

  listEl.addEventListener('click', function (e) {
    if (!e.target.classList.contains('save')) return;
    var card = e.target.closest('.enq');
    var body = { status: card.querySelector('select').value, notes: card.querySelector('textarea').value };
    e.target.textContent = 'Saving…';
    api('/api/enquiries/' + card.dataset.id, { method: 'PATCH', body: JSON.stringify(body) })
      .then(function () { e.target.textContent = 'Saved'; card.dataset.status = body.status; setTimeout(function () { e.target.textContent = 'Save'; }, 1500); })
      .catch(function (err) { e.target.textContent = 'Save'; msg.textContent = err.message; });
  });

  document.getElementById('csv').addEventListener('click', function () {
    var cols = ['id', 'created_at', 'status', 'name', 'company', 'email', 'phone', 'stage', 'building_type', 'location', 'message', 'notes'];
    var csv = [cols.join(',')].concat(rows.map(function (r) {
      return cols.map(function (c) { return '"' + String(r[c] == null ? '' : r[c]).replace(/"/g, '""') + '"'; }).join(',');
    })).join('\r\n');
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
    a.download = 'prove-requests.csv';
    a.click();
  });

  if (token()) load();
})();
