/* Helcim card form for our sites. Usage:
 *   <script src="helcim-pay.js" defer></script>
 *   HelcimPay.open({ endpoint: 'pay.php', ref: 'ORDERKEY', onPaid: r => location.href = r.next, onError: msg => alert(msg) });
 * The endpoint looks up the price itself (the page never sends an amount).
 * The card box is Helcim's own secure window: card numbers never reach our server. */
(function () {
  var SRC = 'https://secure.helcim.app/helcim-pay/services/start.js';
  function load(cb) {
    if (window.appendHelcimPayIframe) return cb();
    var s = document.createElement('script'); s.src = SRC; s.onload = cb;
    s.onerror = function () { cb(new Error('The card form could not load. Please try again.')); };
    document.head.appendChild(s);
  }
  function post(url, data) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'same-origin', body: JSON.stringify(data) })
      .then(function (r) { return r.json(); });
  }
  window.HelcimPay = {
    open: function (o) {
      var fail = o.onError || function (m) { alert(m); };
      post(o.endpoint, { action: 'start', ref: o.ref }).then(function (r) {
        if (!r || !r.checkoutToken) return fail((r && r.error) || 'The card form could not open. Please try again.');
        var token = r.checkoutToken;
        load(function (err) {
          if (err) return fail(err.message);
          function onMsg(ev) {
            var d = ev.data || {};
            if (d.eventName !== 'helcim-pay-js-' + token) return;
            if (d.eventStatus === 'SUCCESS') {
              window.removeEventListener('message', onMsg);
              post(o.endpoint, { action: 'confirm', ref: o.ref, checkoutToken: token, eventMessage: d.eventMessage }).then(function (c) {
                if (window.removeHelcimPayIframe) removeHelcimPayIframe();
                if (c && c.ok) (o.onPaid || function () { location.reload(); })(c);
                else fail((c && c.error) || 'We could not confirm the payment. You have not been charged twice; please contact us.');
              }, function () { fail('We could not confirm the payment. Please contact us before trying again.'); });
            } else if (d.eventStatus === 'ABORTED') {
              fail('The card was declined. Please check the details or try another card.');
            } else if (d.eventStatus === 'HIDE') {
              window.removeEventListener('message', onMsg);
              if (o.onClose) o.onClose();
            }
          }
          window.addEventListener('message', onMsg);
          appendHelcimPayIframe(token, true);
        });
      }, function () { fail('The card form could not open. Please try again.'); });
    }
  };
})();
