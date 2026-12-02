// PROVE Commissioning — provecx.ca
(function () {
  // Mobile menu
  var btn = document.querySelector('.menu-toggle');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Footer year
  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();

  // Reveal on scroll
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Contact form: save the request to the PROVE database (POST /api/enquiry)
  var form = document.getElementById('contact-form');
  if (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var f = form.elements;
      var note = document.getElementById('form-note');
      var btnSubmit = form.querySelector('button[type=submit]');
      var setNote = function (msg, bad) { note.textContent = msg; note.style.color = bad ? '#B3261E' : ''; };
      if (!f.name.value.trim() || !f.email.value.trim() || f.message.value.trim().length < 10) {
        setNote('Please add your name, email and a few project details.', true);
        return;
      }
      var payload = {};
      ['name', 'company', 'email', 'phone', 'stage', 'location', 'message', 'website'].forEach(function (k) { payload[k] = f[k] ? f[k].value : ''; });
      payload.building_type = f.type.value;
      btnSubmit.disabled = true;
      setNote('Sending…');
      fetch('/api/enquiry', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(payload) })
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
        .then(function (res) {
          if (!res.ok) throw new Error(res.body && res.body.error || 'Could not send.');
          Array.prototype.forEach.call(form.children, function (el) { if (el.id !== 'form-success') el.hidden = true; });
          document.getElementById('form-success').hidden = false;
        })
        .catch(function (err) {
          btnSubmit.disabled = false;
          setNote((err && err.message ? err.message + ' ' : '') + 'If this keeps happening, email info@provecx.ca.', true);
        });
    });
  }
})();
