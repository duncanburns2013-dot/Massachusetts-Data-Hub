/* Share buttons and author credit, matching the main hub footer. One file, so the
   wording lives in one place. The hub's "All data from official government
   sources" line is left off: several pages also cite MLS, KFF or think-tank
   figures. Include with a script tag just before </body>. */
(function () {
  var canon = document.querySelector('link[rel="canonical"]');
  var u = encodeURIComponent(canon ? canon.href : location.href.split('#')[0]);
  var t = encodeURIComponent(document.title);

  function btn(href, name, label, path) {
    return '<a class="cf-btn" href="' + href + '" target="_blank" rel="noopener" aria-label="' + name +
      '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + path + '"/></svg>' + label + '</a>';
  }

  var css = document.createElement('style');
  css.textContent =
    '#credit-footer{clear:both;position:relative;z-index:1;text-align:center;padding:36px 24px;font-size:12px;line-height:2;color:rgba(11,17,19,.8);border-top:1px solid rgba(11,17,19,.07)}' +
    '#credit-footer .cf-bar{display:flex;justify-content:center;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:20px}' +
    '#credit-footer .cf-label{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.08em}' +
    '#credit-footer .cf-btn{display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border-radius:8px;font-weight:600;line-height:1.4;color:#0B1113;background:rgba(11,17,19,.03);border:1px solid rgba(11,17,19,.07);text-decoration:none}' +
    '#credit-footer .cf-btn:hover{background:rgba(11,17,19,.07);border-color:rgba(11,17,19,.44)}' +
    '#credit-footer svg{width:14px;height:14px;fill:currentColor;flex-shrink:0}' +
    '#credit-footer .cf-gh{color:inherit;font-weight:600;text-decoration:none;border-bottom:1px solid rgba(246,197,27,.6)}' +
    '@media print{#credit-footer .cf-bar{display:none}}';
  document.head.appendChild(css);

  var el = document.createElement('div');
  el.id = 'credit-footer';
  el.innerHTML =
    '<div class="cf-bar"><span class="cf-label">Share this data:</span>' +
    btn('https://x.com/intent/tweet?text=' + t + '&url=' + u, 'Share on X', 'Post',
      'M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z') +
    btn('https://www.facebook.com/sharer/sharer.php?u=' + u, 'Share on Facebook', 'Share',
      'M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z') +
    btn('https://www.linkedin.com/sharing/share-offsite/?url=' + u, 'Share on LinkedIn', 'Share',
      'M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z') +
    btn('https://reddit.com/submit?url=' + u + '&title=' + t, 'Share on Reddit', 'Post',
      'M12 0A12 12 0 000 12a12 12 0 0012 12 12 12 0 0012-12A12 12 0 0012 0zm5.01 4.744c.688 0 1.25.561 1.25 1.249a1.25 1.25 0 01-2.498.056l-2.597-.547-.8 3.747c1.824.07 3.48.632 4.674 1.488.308-.309.73-.491 1.207-.491.968 0 1.754.786 1.754 1.754 0 .716-.435 1.333-1.01 1.614a3.111 3.111 0 01.042.52c0 2.694-3.13 4.87-7.004 4.87-3.874 0-7.004-2.176-7.004-4.87 0-.183.015-.366.043-.534A1.748 1.748 0 014.028 12c0-.968.786-1.754 1.754-1.754.463 0 .898.196 1.207.49 1.207-.883 2.878-1.43 4.744-1.487l.885-4.182a.342.342 0 01.14-.197.35.35 0 01.238-.042l2.906.617a1.214 1.214 0 011.108-.701zM9.25 12C8.561 12 8 12.562 8 13.25c0 .687.561 1.248 1.25 1.248.687 0 1.248-.561 1.248-1.249 0-.688-.561-1.249-1.249-1.249zm5.5 0c-.687 0-1.248.561-1.248 1.25 0 .687.561 1.248 1.249 1.248.688 0 1.249-.561 1.249-1.249 0-.687-.562-1.249-1.25-1.249zm-5.466 3.99a.327.327 0 00-.231.094.33.33 0 000 .463c.842.842 2.484.913 2.961.913.477 0 2.105-.056 2.961-.913a.361.361 0 000-.462.342.342 0 00-.461 0c-.545.533-1.684.73-2.512.73-.828 0-1.979-.196-2.512-.73a.326.326 0 00-.206-.095z') +
    btn('mailto:?subject=' + t + '&body=' + u, 'Share by email', 'Email',
      'M1.5 8.67v8.58a3 3 0 003 3h15a3 3 0 003-3V8.67l-8.928 5.493a3 3 0 01-3.144 0L1.5 8.67zM22.5 6.908V6.75a3 3 0 00-3-3h-15a3 3 0 00-3 3v.158l9.714 5.978a1.5 1.5 0 001.572 0L22.5 6.908z') +
    '</div>' +
    '<a class="cf-gh" href="https://github.com/duncanburns2013-dot/Massachusetts-Data-Hub" target="_blank" rel="noopener">GitHub Repository</a><br>' +
    '<span>Massachusetts Data Hub &middot; Compiled by Duncan Burns</span>';
  document.body.appendChild(el);
})();
