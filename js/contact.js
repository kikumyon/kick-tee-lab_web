/* お問い合わせフォーム：ページを移動せずに送り、その場で完了の表示に替える */
(function () {
  var form = document.getElementById('contact-form');
  if (!form) return;
  var done = document.getElementById('contact-done');
  var error = document.getElementById('contact-error');
  var button = form.querySelector('button[type=submit]');
  var label = button.innerHTML;
  var busy = false;

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (busy) return;
    busy = true;
    error.hidden = true;
    button.disabled = true;
    button.textContent = form.dataset.sending;

    var stop = new AbortController();
    var timer = setTimeout(function () { stop.abort(); }, 30000);
    fetch(form.action, { method: 'POST', body: new URLSearchParams(new FormData(form)), signal: stop.signal })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        if (!r.ok) throw new Error(r.error);
        form.hidden = true;
        done.hidden = false;
        done.focus();
        done.scrollIntoView({ block: 'center' });
      })
      .catch(function () {
        error.hidden = false;
        error.focus();
      })
      .then(function () {
        clearTimeout(timer);
        busy = false;
        button.disabled = false;
        button.innerHTML = label;
      });
  });
})();
