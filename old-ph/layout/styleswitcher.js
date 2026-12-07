/* Style switcher for the old Pikachu's Hideaway.
   Same idea as the 2006 original (setActiveStyleSheet('nav1'/'nav2'/'nav3')).
   The style choices are the titled <link> tags in each page's <head>
   (nav1 = Ocean Blue, nav2 = Cute Electric, nav3 = Plasma). The dropdown
   (#styleswitch) calls setActiveStyleSheet() on change.

   How it works now (2026): the titled links are left alone. The chosen style
   is loaded through one extra, untitled link (#ph-theme) that this script adds
   after them, and switching styles just changes that link's address.
   Flipping the titled links between "stylesheet" and "alternate stylesheet"
   (the old way) made Firefox reload them in the background and sometimes
   show the wrong one, so this avoids that completely.

   The choice is kept in both localStorage and a cookie. Each saved choice
   carries the time it was made ("nav3|1765100000000"), and a page uses
   whichever saved copy is newest. Some browsers (Firefox, when pages are
   opened straight from the disk) give every page its own localStorage, so
   one page could otherwise hold an older choice. */

/* The titled style links, as {title: href}. */
function themeHrefs() {
  var out = {}, links = document.getElementsByTagName("link");
  for (var i = 0; i < links.length; i++) {
    var a = links[i], rel = (a.getAttribute("rel") || "").toLowerCase(), t = a.getAttribute("title");
    if (t && rel.indexOf("style") != -1 && !out[t]) out[t] = a.getAttribute("href");
  }
  return out;
}

var currentStyle = null;

/* Turns on the style called title. Returns false if the page has no such style. */
function showStyleSheet(title) {
  var href = themeHrefs()[title];
  if (!href) return false;
  var link = document.getElementById("ph-theme");
  if (!link) {
    link = document.createElement("link");
    link.id = "ph-theme";
    link.rel = "stylesheet";
    link.type = "text/css";
    (document.head || document.getElementsByTagName("head")[0]).appendChild(link);
  }
  if (link.getAttribute("href") != href) link.setAttribute("href", href);
  currentStyle = title;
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
  return currentStyle;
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
   Values saved before the timestamps were added ("nav3") count as the oldest. */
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
  if (!saved || !showStyleSheet(saved)) syncStyleMenu(currentStyle || "nav2");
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
