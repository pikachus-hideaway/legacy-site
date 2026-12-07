/* Style switcher for the old Pikachu's Hideaway.
   Same idea as the 2006 original (setActiveStyleSheet('nav1'/'nav2'/'nav3')),
   updated in 2026 so it works in modern browsers: the chosen alternate
   stylesheet is switched to rel="stylesheet" (browsers don't reliably load
   an alternate sheet just because it's enabled), and the choice is kept in
   both localStorage and a cookie. The style links were later replaced by a
   dropdown (#styleswitch) that calls setActiveStyleSheet() on change.

   Each saved choice carries the time it was made ("nav3|1765100000000"), and
   a page uses whichever saved copy is newest. That matters because some
   browsers (Firefox, when pages are opened straight from the disk) give every
   page its own localStorage, so one page could hold an older choice than the
   one you just made on another page. */
function themeLinks() {
  var out = [], links = document.getElementsByTagName("link");
  for (var i = 0; i < links.length; i++) {
    var a = links[i], rel = (a.getAttribute("rel") || "").toLowerCase();
    if (rel.indexOf("style") != -1 && a.getAttribute("title")) out.push(a);
  }
  return out;
}

/* Turns on the style called title. Returns false if the page has no such style. */
function showStyleSheet(title) {
  var links = themeLinks(), found = false;
  for (var i = 0; i < links.length; i++) if (links[i].getAttribute("title") == title) found = true;
  if (!found) return false;
  for (var i = 0; i < links.length; i++) {
    var a = links[i], on = a.getAttribute("title") == title;
    a.setAttribute("rel", on ? "stylesheet" : "alternate stylesheet");
    a.disabled = !on;
  }
  syncStyleMenu(title);
  return true;
}

/* Called by the Style Switcher dropdown: turn the style on and remember it. */
function setActiveStyleSheet(title) {
  if (!showStyleSheet(title)) return;
  var value = title + "|" + new Date().getTime();
  try { localStorage.setItem("ph-style", value); } catch (e) {}
  document.cookie = "style=" + encodeURIComponent(value) + "; max-age=" + 365 * 24 * 3600 + "; path=/";
}

function getActiveStyleSheet() {
  var links = themeLinks();
  for (var i = 0; i < links.length; i++) if (!links[i].disabled && links[i].getAttribute("rel") == "stylesheet") return links[i].getAttribute("title");
  return null;
}

/* Keeps the Style Switcher dropdown showing the style in use. */
function syncStyleMenu(title) {
  var sel = document.getElementById("styleswitch");
  if (sel && title) sel.value = title;
}

function readCookie(name) {
  var m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
  if (!m) return null;
  try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
}

/* "nav3|1765100000000" -> {title: "nav3", time: 1765100000000}.
   Values saved before this change ("nav3") count as the oldest. */
function parseSaved(value) {
  if (!value) return null;
  var parts = String(value).split("|");
  return { title: parts[0], time: parseInt(parts[1], 10) || 0 };
}

/* The most recently chosen style, from whichever store has the newer one. */
function savedStyleSheet() {
  var fromStorage = null;
  try { fromStorage = parseSaved(localStorage.getItem("ph-style")); } catch (e) {}
  var fromCookie = parseSaved(readCookie("style"));
  var best = fromStorage;
  if (fromCookie && (!best || fromCookie.time > best.time)) best = fromCookie;
  return best ? best.title : null;
}

function applySavedStyleSheet() {
  var saved = savedStyleSheet();
  if (!saved || !showStyleSheet(saved)) syncStyleMenu(getActiveStyleSheet() || "nav2");
}

(function () {
  /* Apply right away (the style links come before this script in <head>),
     so the page doesn't flash the default style first. */
  applySavedStyleSheet();
  /* Run again once the page is built, so the dropdown shows the right style. */
  if (document.readyState == "loading") document.addEventListener("DOMContentLoaded", applySavedStyleSheet);
  /* Check again each time the page is shown. Pages reopened with
     Back/Forward may come from the browser's memory without running scripts
     again, or be reloaded with the browser putting back the dropdown's old
     value after the step above; either way the newest saved style wins. */
  window.addEventListener("pageshow", applySavedStyleSheet);
})();
