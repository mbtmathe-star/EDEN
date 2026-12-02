/* loaded first on every page: font flag, analytics, error logging */
(function (h) {
  var r = function () { h.classList.add('fonts-ready'); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(r);
  setTimeout(r, 2500);
})(document.documentElement);
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
gtag('js', new Date()); gtag('config', 'G-WWD577N0KL'); gtag('config', 'AW-16936927334');
/* error logging: script errors go to Google Analytics as "exception" (max 5 a page, no personal data) */
(function () {
  var n = 0;
  var log = function (m) { if (n++ < 5) gtag('event', 'exception', { description: String(m).slice(0, 140), fatal: false, page_path: location.pathname }); };
  window.addEventListener('error', function (e) {
    if (e.target && e.target.tagName === 'IMG') { e.target.classList.add('img-fail'); log('image failed: ' + (e.target.getAttribute('src') || '')); }
    else if (e.message) log(e.message);
  }, true);
  window.addEventListener('unhandledrejection', function (e) { log('promise: ' + ((e.reason && e.reason.message) || 'rejected')); });
})();
