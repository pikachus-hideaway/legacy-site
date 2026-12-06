// Pikachu's Hideaway: small helpers that replace the old Prototype/Lightbox scripts.
(function () {
  // Affiliates: hover a name to see its button (like the 2009 version).
  var box = document.getElementById('affie-button');
  if (box) {
    var base = box.getAttribute('src').replace(/hover\.jpg$/, 'affiliates/'), idle = box.getAttribute('src');
    document.querySelectorAll('a.affie').forEach(function (a) {
      a.addEventListener('mouseenter', function () { box.src = base + a.dataset.img; });
      a.addEventListener('mouseleave', function () { box.src = idle; });
      new Image().src = base + a.dataset.img;
    });
  }
  // Lightbox: any link with rel="lightbox..." opens its image in an overlay.
  var links = Array.prototype.slice.call(document.querySelectorAll('a[rel^="lightbox"]'));
  if (!links.length) return;
  var ov = document.createElement('div');
  ov.className = 'lb-overlay';
  ov.innerHTML = '<figure><img alt=""><figcaption></figcaption></figure>' +
    '<button class="lb-prev" aria-label="Previous">&#8249; Prev</button>' +
    '<button class="lb-next" aria-label="Next">Next &#8250;</button>' +
    '<button class="lb-close" aria-label="Close">&times;</button>';
  document.body.appendChild(ov);
  var img = ov.querySelector('img'), cap = ov.querySelector('figcaption'), idx = 0, group = links;
  function show(i) {
    idx = (i + group.length) % group.length;
    img.src = group[idx].href; cap.textContent = group[idx].title || '';
    ov.classList.add('open');
  }
  function close() { ov.classList.remove('open'); }
  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      group = links.filter(function (b) { return b.rel === a.rel; });
      show(group.indexOf(a));
    });
  });
  ov.querySelector('.lb-prev').onclick = function (e) { e.stopPropagation(); show(idx - 1); };
  ov.querySelector('.lb-next').onclick = function (e) { e.stopPropagation(); show(idx + 1); };
  ov.querySelector('.lb-close').onclick = close;
  ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
  document.addEventListener('keydown', function (e) {
    if (!ov.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
  });
})();
