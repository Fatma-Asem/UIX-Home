// Search + mobile menu. Everything works without JS too (all links are plain HTML).
(function () {
  // Ignore case, spaces, dashes so "userflow" matches "User Flow"
  function norm(str) {
    return (str || "").toLowerCase().replace(/[\s\-_]+/g, "");
  }

  // Mobile menu toggle
  var sidebar = document.getElementById("sidebar");
  var header = document.querySelector(".header-inner");
  if (sidebar && header) {
    var btn = document.createElement("button");
    btn.className = "menu-toggle";
    btn.type = "button";
    btn.setAttribute("aria-expanded", "false");
    btn.textContent = "المصطلحات";
    btn.addEventListener("click", function () {
      var open = sidebar.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(open));
    });
    header.appendChild(btn);
  }

  // Search: filter sidebar items and index cards
  var input = document.getElementById("search");
  if (!input) return;

  var items = Array.prototype.slice.call(document.querySelectorAll("[data-search]"));
  var groups = Array.prototype.slice.call(document.querySelectorAll("[data-group]"));
  var count = document.getElementById("count");
  var empty = document.getElementById("empty");
  var total = document.querySelectorAll("#sidebar [data-search]").length;

  function apply() {
    var q = norm(input.value);
    var shown = 0;

    items.forEach(function (el) {
      var match = !q || norm(el.getAttribute("data-search")).indexOf(q) !== -1;
      el.hidden = !match;
      if (match) shown++;
    });

    groups.forEach(function (g) {
      var anyVisible = g.querySelector("[data-search]:not([hidden])");
      g.hidden = !anyVisible;
    });

    var sidebarShown = document.querySelectorAll("#sidebar [data-search]:not([hidden])").length;
    if (count) count.textContent = q ? sidebarShown + " نتيجة" : total + " مصطلح";
    if (empty) empty.hidden = shown !== 0;
  }

  input.addEventListener("input", apply);
  apply();
})();
