(function () {
  var STORAGE_PREFIX = 'santa-2026-opened-';

  document.querySelectorAll('.receiver-page[data-friend]').forEach(function (card) {
    var friendId = card.getAttribute('data-friend');
    var openingCode = card.getAttribute('data-code');
    var zone = card.querySelector('.gift-zone');
    if (!zone) return;

    var wrapped = zone.querySelector('.gift-wrapped');
    var unwrapped = zone.querySelector('.gift-unwrapped');
    var form = zone.querySelector('.open-gift-form');
    var error = zone.querySelector('.code-error');
    var storageKey = STORAGE_PREFIX + friendId;

    function reveal(moveFocus) {
      if (wrapped) wrapped.hidden = true;
      if (unwrapped) {
        unwrapped.hidden = false;
        if (moveFocus) {
          var heading = unwrapped.querySelector('h2');
          if (heading) heading.focus({ preventScroll: false });
        }
      }
    }

    function isStoredOpened() {
      try {
        return window.localStorage.getItem(storageKey) === '1';
      } catch (e) {
        return false;
      }
    }

    function storeOpened() {
      try {
        window.localStorage.setItem(storageKey, '1');
      } catch (e) {
        // localStorage unavailable: reveal still works for this page view.
      }
    }

    if (isStoredOpened()) reveal(false);

    if (!form) return;

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var input = form.querySelector('.opening-code');
      if (!input) return;
      var value = input.value.trim();

      if (value === String(openingCode)) {
        storeOpened();
        reveal(true);
      } else {
        if (error) error.hidden = false;
        input.value = '';
        input.focus();
      }
    });
  });
})();
