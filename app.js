// Client-side search on the index page. Works without JS too (all terms are listed).
(function () {
  var input = document.getElementById("search");
  if (!input) return;

  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));
  var sections = Array.prototype.slice.call(document.querySelectorAll(".category"));
  var count = document.getElementById("count");
  var empty = document.getElementById("empty");

  // Ignore case, spaces, dashes so "userflow" matches "User Flow"
  function norm(str) {
    return (str || "").toLowerCase().replace(/[\s\-_]+/g, "");
  }

  function apply() {
    var q = norm(input.value);
    var shown = 0;

    cards.forEach(function (card) {
      var match = !q || norm(card.getAttribute("data-search")).indexOf(q) !== -1;
      card.hidden = !match;
      if (match) shown++;
    });

    sections.forEach(function (sec) {
      var anyVisible = sec.querySelector(".card:not([hidden])");
      sec.hidden = !anyVisible;
    });

    if (count) {
      count.textContent = q ? shown + " نتيجة" : cards.length + " مصطلح";
    }
    if (empty) empty.hidden = shown !== 0;
  }

  input.addEventListener("input", apply);
  apply();
})();
