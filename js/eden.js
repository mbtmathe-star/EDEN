/* Eden site behaviour: smooth scroll, header state, menu + booking overlays, scroll reveals, parallax band,
   gallery strip + lightbox, enquiry forms (FormSubmit). No dependencies. */
(function () {
  var d = document, root = d.documentElement, body = d.body;
  root.classList.remove('no-js');
  /* motion is always on: the owner wants the scroll animation for every visitor,
     including devices set to reduce motion */
  var reduce = false;

  /* smooth, gliding scroll like the reference. Native scroll position is kept, so the header,
     reveals and links keep working; it is paused while an overlay is open. */
  var lenis = null;
  if (window.Lenis && !reduce) {
    lenis = new window.Lenis({ lerp: 0.08, wheelMultiplier: 1.2, smoothWheel: true });
    var loop = function (t) { lenis.raf(t); requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
    d.querySelectorAll('a[href^="#"]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        var h = a.getAttribute('href'); if (h.length < 2) return;
        var t = d.querySelector(h); if (!t) return;
        e.preventDefault(); lenis.scrollTo(t, { offset: -70 });
      });
    });
    d.querySelectorAll('.menu-body,.book-panel').forEach(function (el) { el.setAttribute('data-lenis-prevent', ''); });
  }
  function lock(on) {
    body.classList.toggle('locked', on);
    if (lenis) { if (on) lenis.stop(); else lenis.start(); }
  }

  /* home hero (reference): pinned while the page slides over it; the photo slowly zooms
     back in and the heading fades as you scroll. Starts after the load-in animation ends. */
  var ph = d.querySelector('.pq-hero');
  if (ph) {
    var pimg = ph.querySelector('.hero-img'), ptxt = ph.querySelector('.hero-c'), introDone = false;
    var scrub = function () {
      var vh = window.innerHeight, y = window.scrollY, p = Math.min(1, Math.max(0, y / vh));
      if (introDone) pimg.style.transform = 'scale(' + (1 + 0.1 * p).toFixed(4) + ')';
      ptxt.style.opacity = (1 - Math.min(1, y / (vh * 0.12))).toFixed(3);
      ph.style.visibility = y > vh * 1.02 ? 'hidden' : '';
    };
    var finish = function () { if (introDone) return; introDone = true; ph.classList.add('intro-done'); scrub(); };
    pimg.addEventListener('animationend', finish);
    setTimeout(finish, 3200);
    if (lenis) lenis.on('scroll', scrub);
    else { var sTick = false; window.addEventListener('scroll', function () { if (!sTick) { sTick = true; requestAnimationFrame(function () { scrub(); sTick = false; }); } }, { passive: true }); }
    window.addEventListener('resize', scrub);
    scrub();
  }

  /* header: transparent over the hero, solid once scrolled */
  var hdr = d.querySelector('.hdr');
  if (hdr && !hdr.classList.contains('plain')) {
    var onScroll = function () { hdr.classList.toggle('solid', window.scrollY > 60); };
    onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* overlays (menu + booking panel) */
  var lastFocus = null;
  function openLayer(el) {
    lastFocus = d.activeElement; el.classList.add('open'); el.setAttribute('aria-hidden', 'false');
    lock(true);
    var f = el.querySelector('input,select,button,a'); if (f) setTimeout(function () { f.focus(); }, 60);
  }
  function closeLayer(el) {
    el.classList.remove('open'); el.setAttribute('aria-hidden', 'true'); lock(false);
    if (lastFocus) lastFocus.focus();
  }
  d.querySelectorAll('[data-open]').forEach(function (b) {
    b.addEventListener('click', function (e) {
      var el = d.getElementById(b.getAttribute('data-open')); if (!el) return;
      e.preventDefault(); openLayer(el);
    });
  });
  d.querySelectorAll('[data-close]').forEach(function (b) {
    b.addEventListener('click', function () { closeLayer(b.closest('.menu,.book')); });
  });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var o = d.querySelector('.menu.open,.book.open'); if (o) closeLayer(o);
  });

  /* booking panel: trampoline goes straight to its own booking site; everything else
     hands its details to the contact form */
  var bf = d.getElementById('bookForm');
  if (bf) {
    var kind = bf.querySelector('[name=kind]'), dates = bf.querySelector('.dates');
    var sync = function () {
      var v = kind.value;
      dates.style.display = (v === 'Trampoline Park') ? 'none' : '';
      bf.querySelector('.lbl-in').textContent = v === 'Accommodation' ? 'Check-in' : 'Date';
      bf.querySelector('.lbl-out').parentNode.style.display = v === 'Accommodation' ? '' : 'none';
      var bn = bf.querySelector('.bk-note'); if (bn) bn.style.display = v === 'Accommodation' ? '' : 'none';
    };
    kind.addEventListener('change', sync); sync();
    var today = new Date().toISOString().slice(0, 10);
    bf.querySelectorAll('input[type=date]').forEach(function (i) { i.min = today; });
    bf.addEventListener('submit', function (e) {
      e.preventDefault();
      if (kind.value === 'Trampoline Park') { location.href = 'https://www.kimberleytrampolinepark.co.za/book#book'; return; }
      var q = new URLSearchParams();
      ['kind', 'arrive', 'depart', 'guests'].forEach(function (n) {
        var el = bf.querySelector('[name=' + n + ']'); if (el && el.value && el.offsetParent !== null) q.set(n, el.value);
      });
      location.href = bf.getAttribute('action') + '?' + q.toString() + '#enquire';
    });
  }

  /* reveal on scroll */
  var rv = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add('in'); });

  /* photos settle from slightly zoomed to normal as they enter (reference behaviour).
     The animation waits until the photo is loaded and decoded, so it never pops in half way. */
  var reveals = d.querySelectorAll('.reveal');
  var settleIn = function (r) {
    var im = r.querySelector('img');
    var go = function () { requestAnimationFrame(function () { r.classList.add('in'); }); };
    if (!im || (im.complete && im.naturalWidth)) { (im && im.decode ? im.decode().catch(function () {}) : Promise.resolve()).then(go); }
    else { im.addEventListener('load', function () { (im.decode ? im.decode().catch(function () {}) : Promise.resolve()).then(go); }, { once: true }); im.addEventListener('error', go, { once: true }); }
  };
  if ('IntersectionObserver' in window && !reduce) {
    /* watch the frame around the photo */
    var rio = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        var r = en.target.querySelector('.reveal'); if (r) settleIn(r);
        rio.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.05 });
    reveals.forEach(function (el) { rio.observe(el.parentNode); });
  } else reveals.forEach(function (el) { el.classList.add('in'); });

  /* gentle parallax on full-bleed bands */
  var bands = d.querySelectorAll('.band img');
  if (bands.length && !reduce) {
    var tick = false;
    var par = function () {
      bands.forEach(function (img) {
        var r = img.parentNode.getBoundingClientRect(), vh = window.innerHeight;
        if (r.bottom < 0 || r.top > vh) return;
        var p = (r.top + r.height / 2 - vh / 2) / (vh + r.height);
        img.style.transform = 'translate3d(0,' + (p * -18).toFixed(2) + '%,0)';
      });
      tick = false;
    };
    if (lenis) lenis.on('scroll', par);
    else window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(par); } }, { passive: true });
    window.addEventListener('resize', par);
    par();
  }

  /* horizontal strip arrows */
  d.querySelectorAll('[data-strip]').forEach(function (nav) {
    var s = d.getElementById(nav.getAttribute('data-strip'));
    nav.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        s.scrollBy({ left: (b.dataset.dir === 'prev' ? -1 : 1) * s.clientWidth * 0.8, behavior: reduce ? 'auto' : 'smooth' });
      });
    });
  });

  /* lightbox for any [data-lb] group */
  var groups = {};
  d.querySelectorAll('a[data-lb]').forEach(function (a) {
    var g = a.getAttribute('data-lb'); (groups[g] = groups[g] || []).push(a);
  });
  if (Object.keys(groups).length) {
    var lb = d.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo viewer');
    lb.innerHTML = '<img alt=""><button class="x" aria-label="Close">&#x2715;</button><button class="pv" aria-label="Previous photo">&#8592;</button><button class="nx" aria-label="Next photo">&#8594;</button><div class="cnt"></div>';
    body.appendChild(lb);
    var cur = [], idx = 0, im = lb.querySelector('img'), cnt = lb.querySelector('.cnt'), opener = null;
    var show = function (i) {
      idx = (i + cur.length) % cur.length; var a = cur[idx];
      im.src = a.href; im.alt = (a.querySelector('img') || {}).alt || '';
      cnt.textContent = (idx + 1) + ' / ' + cur.length;
    };
    var close = function () { lb.classList.remove('open'); lock(false); if (opener) opener.focus(); };
    Object.keys(groups).forEach(function (g) {
      groups[g].forEach(function (a, i) {
        a.addEventListener('click', function (e) {
          e.preventDefault(); opener = a; cur = groups[g]; show(i);
          lb.classList.add('open'); lock(true); lb.querySelector('.x').focus();
        });
      });
    });
    lb.querySelector('.x').onclick = close;
    lb.querySelector('.pv').onclick = function () { show(idx - 1); };
    lb.querySelector('.nx').onclick = function () { show(idx + 1); };
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    d.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(idx - 1); else if (e.key === 'ArrowRight') show(idx + 1);
    });
  }

  /* enquiry form: prefill from the booking panel, send through FormSubmit */
  var ef = d.getElementById('enquiryForm');
  if (ef) {
    var qs = new URLSearchParams(location.search);
    ['kind', 'arrive', 'depart', 'guests'].forEach(function (n) {
      var el = ef.querySelector('[name=' + n + ']'); if (el && qs.get(n)) el.value = qs.get(n);
    });
    var msg = ef.querySelector('.form-msg'), btn = ef.querySelector('button[type=submit]');
    var busy = false;
    var arr = ef.querySelector('[name=arrive]'), dep = ef.querySelector('[name=depart]'), day = new Date().toISOString().slice(0, 10);
    arr.min = day; dep.min = day;
    var checkDates = function () { dep.setCustomValidity(arr.value && dep.value && dep.value < arr.value ? 'Departure must be after arrival.' : ''); };
    arr.addEventListener('change', checkDates); dep.addEventListener('change', checkDates); checkDates();
    var last = function (v) { try { if (v === undefined) return +localStorage.getItem('edenLastSend') || 0; localStorage.setItem('edenLastSend', v); } catch (e) { return 0; } };
    var say = function (cls, t) { msg.className = 'form-msg ' + cls; msg.textContent = t; };
    /* plain text only: drop control characters and angle brackets, trim */
    var clean = function (v) { return v.replace(/[\u0000-\u0008\u000B-\u001F\u007F<>]/g, '').trim(); };
    ef.addEventListener('submit', function (e) {
      e.preventDefault();
      if (busy) return;
      ef.querySelectorAll('input:not([type=hidden]):not([type=date]),textarea').forEach(function (i) { i.value = clean(i.value); });
      if (!ef.reportValidity()) return;
      if (ef.querySelector('[name=_honey]').value) return;
      if (!navigator.onLine) { say('err', 'You appear to be offline. Please check your connection and try again.'); return; }
      var wait = Math.ceil((60000 - (Date.now() - last())) / 1000);
      if (wait > 0 && wait <= 60) { say('err', 'Your last enquiry was just sent. Please wait ' + wait + ' seconds before sending another.'); return; }
      busy = true; btn.disabled = true; btn.setAttribute('aria-busy', 'true');
      var label = Array.prototype.slice.call(btn.childNodes); btn.textContent = 'Sending…';
      msg.className = 'form-msg';
      var ctl = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
      var sig = ctl ? ctl.signal : undefined, data = {};
      new FormData(ef).forEach(function (v, k) { data[k] = v; });
      fetch('/api/enquiry', {
        method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(data), signal: sig
      }).then(function (r) {
        /* no email key on the server yet: send through FormSubmit */
        return r.status !== 501 ? r : fetch('https://formsubmit.co/ajax/contact@welcometoeden.co.za', {
          method: 'POST', headers: { 'Accept': 'application/json' }, body: new FormData(ef), signal: sig, credentials: 'omit'
        });
      }).then(function (r) {
        if (r.status === 429) throw new Error('rate');
        return r.json().then(function (d2) { if (!r.ok || String(d2.success) === 'false') throw new Error('rejected'); });
      }).then(function () {
        last(Date.now()); ef.reset();
        say('ok', 'Thank you! Your enquiry has been sent and we will contact you shortly.');
      }).catch(function (er) {
        if (window.gtag) window.gtag('event', 'exception', { description: 'enquiry form: ' + er.name, fatal: false });
        say('err', er.message === 'rate' ? 'Too many enquiries were sent in a short time. Please try again in 10 minutes, or call or WhatsApp us on +27 60 333 9333.'
          : er.name === 'AbortError'
          ? 'This is taking longer than usual and we cannot confirm your enquiry was sent. Please call or WhatsApp us on +27 60 333 9333.'
          : 'Sorry, your enquiry could not be sent. Please try again, or call or WhatsApp us on +27 60 333 9333.');
      }).then(function () {
        clearTimeout(timer); busy = false; btn.disabled = false; btn.removeAttribute('aria-busy');
        btn.textContent = ''; label.forEach(function (n) { btn.appendChild(n); });
      });
    });
  }

  /* gallery tabs: highlight the group in view */
  var gnav = d.querySelector('.gal-nav');
  if (gnav && 'IntersectionObserver' in window) {
    var tabs = gnav.querySelectorAll('a');
    var gio = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        tabs.forEach(function (t) { t.classList.toggle('on', t.getAttribute('href') === '#' + en.target.id); });
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    d.querySelectorAll('.gal-group').forEach(function (g) { gio.observe(g); });
  }

  /* Facebook video: loads only when scrolled near, plays muted once; visitors use the player's own controls */
  var fv = d.querySelector('.fbv');
  if (fv && 'IntersectionObserver' in window) {
    var pl = null, seen = false, started = false, ended = false;
    var begin = function () { if (pl && seen && !started) { started = true; pl.mute(); pl.play(); } };
    var loadSdk = function () {
      if (window.FB) return;
      window.fbAsyncInit = function () {
        FB.init({ xfbml: true, version: 'v21.0' });
        FB.Event.subscribe('xfbml.ready', function (m) {
          if (m.type !== 'video') return;
          pl = m.instance; pl.subscribe('finishedPlaying', function () { ended = true; });
          begin();
        });
      };
      /* let Facebook's player start by itself */
      new MutationObserver(function (_, o) {
        var f = fv.querySelector('iframe'); if (!f || /autoplay/.test(f.allow)) return;
        o.disconnect(); f.allow = 'autoplay; fullscreen; encrypted-media; picture-in-picture';
        if (f.src) f.src = f.src;
      }).observe(fv, { childList: true, subtree: true, attributes: true, attributeFilter: ['src'] });
      var sc = d.createElement('script'); sc.src = 'https://connect.facebook.net/en_GB/sdk.js'; sc.async = true; sc.crossOrigin = 'anonymous';
      d.head.appendChild(sc);
    };
    new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { loadSdk(); o.disconnect(); } }, { rootMargin: '400px 0px' }).observe(fv);
    new IntersectionObserver(function (es) {
      seen = es[0].isIntersecting;
      if (!started) begin();
      else if (pl && !ended && pl.isMuted()) { if (seen) pl.play(); else pl.pause(); }
    }, { threshold: 0.5 }).observe(fv.querySelector('.fbv-frame'));
  }

  /* hero with several photos: each slides in for 3 seconds, then the next */
  d.querySelectorAll('.slides').forEach(function (box) {
    var im = box.querySelectorAll('img'), n = 0;
    if (im.length < 2) return;
    setInterval(function () {
      if (d.hidden) return;
      var out = im[n], inn = im[n = (n + 1) % im.length];
      if (!inn.complete) { n = (n - 1 + im.length) % im.length; return; }
      box.querySelectorAll('.out').forEach(function (x) { x.classList.remove('out'); });
      inn.style.transition = 'none'; inn.classList.remove('on'); void inn.offsetWidth; inn.style.transition = '';
      out.classList.remove('on'); out.classList.add('out'); inn.classList.add('on');
    }, 3000);
  });

  /* seasonal notices hide themselves after their date */
  d.querySelectorAll('[data-until]').forEach(function (n) { if (new Date() > new Date(n.getAttribute('data-until') + 'T23:59:59')) n.hidden = true; });

  var y = d.getElementById('yr'); if (y) y.textContent = new Date().getFullYear();
})();
