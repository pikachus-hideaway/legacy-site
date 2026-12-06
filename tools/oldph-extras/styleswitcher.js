/* Style switcher for the old Pikachu's Hideaway.
   Same idea as the 2006 original (setActiveStyleSheet('nav1'/'nav2'/'nav3')),
   updated in 2026 so it works in modern browsers: the chosen alternate
   stylesheet is switched to rel="stylesheet" (browsers don't reliably load
   an alternate sheet just because it's enabled), and the choice is kept in
   localStorage, with the old cookie as a fallback. */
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
  try { localStorage.setItem("ph-style", title); } catch (e) {}
  document.cookie = "style=" + title + "; max-age=" + 365 * 24 * 3600 + "; path=/";
}

function getActiveStyleSheet() {
  var links = themeLinks();
  for (var i = 0; i < links.length; i++) if (!links[i].disabled && links[i].getAttribute("rel") == "stylesheet") return links[i].getAttribute("title");
  return null;
}

function readCookie(name) {
  var m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
  return m ? m[1] : null;
}

(function () {
  var saved = null;
  try { saved = localStorage.getItem("ph-style"); } catch (e) {}
  saved = saved || readCookie("style");
  function apply() { if (saved) setActiveStyleSheet(saved); }
  if (document.readyState == "loading") document.addEventListener("DOMContentLoaded", apply); else apply();
})();
