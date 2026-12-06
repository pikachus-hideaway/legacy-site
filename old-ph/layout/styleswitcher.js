/* Style switcher for the old Pikachu's Hideaway.
   Same idea as the 2006 original (setActiveStyleSheet('nav1'/'nav2'/'nav3')),
   updated in 2026 so it works in modern browsers: the chosen alternate
   stylesheet is switched to rel="stylesheet" (browsers don't reliably load
   an alternate sheet just because it's enabled), and the choice is kept in
   localStorage, with the old cookie as a fallback. The style links were
   later replaced by a dropdown (#styleswitch) that calls
   setActiveStyleSheet() on change. */
function themeLinks() {
  var out = [], links = document.getElementsByTagName("link");
  for (var i = 0; i < links.length; i++) {
    var a = links[i], rel = (a.getAttribute("rel") || "").toLowerCase();
    if (rel.indexOf("style") != -1 && a.getAttribute("title")) out.push(a);
  }
  return out;
}

function setActiveStyleSheet(title) {
  var links = themeLinks(), found = false;
  for (var i = 0; i < links.length; i++) if (links[i].getAttribute("title") == title) found = true;
  if (!found) return;
  for (var i = 0; i < links.length; i++) {
    var a = links[i], on = a.getAttribute("title") == title;
    a.setAttribute("rel", on ? "stylesheet" : "alternate stylesheet");
    a.disabled = !on;
  }
  syncStyleMenu(title);
  try { localStorage.setItem("ph-style", title); } catch (e) {}
  document.cookie = "style=" + title + "; max-age=" + 365 * 24 * 3600 + "; path=/";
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
  return m ? m[1] : null;
}

(function () {
  var saved = null;
  try { saved = localStorage.getItem("ph-style"); } catch (e) {}
  saved = saved || readCookie("style");
  function apply() { if (saved) setActiveStyleSheet(saved); else syncStyleMenu("nav2"); }
  if (document.readyState == "loading") document.addEventListener("DOMContentLoaded", apply); else apply();
})();
