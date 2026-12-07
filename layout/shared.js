// Pikachu's Hideaway: the parts that are the same on every 6.0 page.
//
// To change the menu, sidebar, footer or marquee, edit the HTML between the
// backticks (`) below and save. Every page picks up the change the next time
// it is opened. No command to run.
//
// - Write links as if the page were in the top folder of the site, for example
//   "games/natures.html" or "images/buttons/hover.jpg". This script fixes them
//   for pages in subfolders.
// - Don't type a backtick (`) inside the HTML; it ends the block.
// - This file must load before layout/site.js (each page already does that).

var SHARED_MARQUEE = `
<marquee scrolldelay="100">Hello and welcome to Pikachu's Hideaway! &nbsp;&#9733;&nbsp; Pikachu's Hideaway was developed on a Macintosh using freeware such as OpenOffice.org and FileZilla FTP! &nbsp;&#9733;&nbsp; Did you know Pikachu's Hideaway was viewed in over 65 countries worldwide, in places such as all of Western Europe and many parts of Far East Asia? (Source: Google Analytics, February 2009) &nbsp;&#9733;&nbsp; This is a restored copy of the site as it looked around 2009&ndash;2010. &nbsp;&#9733;&nbsp; Clio</marquee>
`;

var SHARED_MENU = `
<p class="category">Site</p>
<ul>
<li><a href="index.html">Splash</a></li>
<li><a href="home.html">Home</a></li>
<li><a href="about-me.html">About Me</a></li>
<li><a href="affiliates.html">Affiliate</a></li>
<li><a href="contact-me.html">Contact Me</a></li>
<li><a href="credits.html">Credits</a></li>
<li><a href="faq.html">FAQ</a></li>
<li><a href="link-to-us.html">Link to Us</a></li>
<li><a href="my-friend-codes.html">My Friend Codes</a></li>
<li><a href="programs-software-used.html">Programs Used</a></li>
<li><a href="site-history.html">Site History</a></li>
</ul>
<p class="category">Pokémon 101</p>
<ul>
<li><a href="pokemon-101/anti-anti-pokemon.html">Anti-Anti-Pokémon</a></li>
<li><a href="pokemon-101/history.html">History</a></li>
<li><a href="pokemon-101/rants-and-raves.html">Rants and Raves</a></li>
<li><a href="pokemon-101/poke-balls.html">The Poké Ball</a></li>
<li><a href="pokemon-101/what-is-pokemon.html">What is Pokémon?</a></li>
</ul>
<p class="category">Pokémon Games</p>
<ul>
<li><a href="games/game-mechanics.html">Game Mechanics</a></li>
<li><a href="games/heartgold-soulsilver/hgss-index.html">Heart Gold/Soul Silver</a></li>
<li><a href="games/diamond-pearl-platinum/dppt-index.html">Diamond/Pearl/Platinum</a></li>
<li><a href="games/mystery-dungeon-2/mystery-dungeon-2-index.html">Mystery Dungeon Time/Darkness/Sky</a></li>
<li><a href="games/mystery-dungeon-1/mystery-dungeon-1-index.html">Mystery Dungeon Red/Blue</a></li>
<li><a href="games/firered-leafgreen/frlg-index.html">Fire Red/Leaf Green</a></li>
<li><a href="games/ruby-sapphire-emerald/rse-index.html">Ruby/Sapphire/Emerald</a></li>
<li><a href="games/gsc-index.html">Gold/Silver/Crystal</a></li>
<li><a href="games/rby-index.html">Red/Blue/Yellow</a></li>
</ul>
<p class="category">Fan Submission</p>
<ul>
<li><a href="fan-submissions/fan-art.html">Fan Art</a></li>
<li><a href="fan-submissions/fan-fiction.html">Fan Fiction</a></li>
<li><a href="fan-submissions/my-fan-fiction.html">My Fiction</a></li>
</ul>
<p class="category">Fun and Free Stuff</p>
<ul>
<li><a href="fun-stuff/free-banners.html">Free Banners</a></li>
<li><a href="fun-stuff/free-layouts.html">Free Layouts</a></li>
<li><a href="fun-stuff/nintendo-world.html">Nintendo World NYC</a></li>
<li><a href="fun-stuff/trainer-oath.html">Pokémon Trainer Oath</a></li>
<li><a href="fun-stuff/skating-pikachu.html">Skating Pikachu</a></li>
<li><a href="fun-stuff/update-humor.html">Update Humor</a></li>
</ul>
<p class="category">Webmaster/IT Help</p>
<ul>
<li><a href="it-help/citing-sources.html">Citing Sources</a></li>
<li><a href="it-help/dos-101.html">DOS 101</a></li>
<li><a href="it-help/dos-commands.html">DOS Commands</a></li>
<li><a href="it-help/ds-wifi-guide.html">DS Wi-Fi Guide</a></li>
<li><a href="it-help/dual-boot-linux.html">Dual Boot Vista/Linux</a></li>
<li><a href="it-help/linux-101.html">Linux 101</a></li>
<li><a href="it-help/linux-terminology.html">Linux Terminology</a></li>
<li><a href="it-help/mac-101.html">Mac 101</a></li>
<li><a href="it-help/remove-dual-boot.html">Removing Dual Boot</a></li>
<li><a href="it-help/webmaster-tips.html">Webmaster Tips</a></li>
</ul>
<p class="category">Archives</p>
<ul>
<li><a href="old-ph/index.html" title="Pikachu&#x27;s Hideaway, 2005&ndash;2007">Old Pikachu&#x27;s Hideaway (2005&ndash;2007)</a></li>
<li><a href="old-ph/2004/index.html">The First Site (2004)</a></li>
</ul>
`;

var SHARED_SIDEBAR = `
<p class="category">Affiliates</p>
<img id="affie-button" src="images/buttons/hover.jpg" width="88" height="31" alt=""><br><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="inapkmnworld.gif" href="https://web.archive.org/web/2010/http://www.kimsites.net/pokemon/index.html">...In a Pokémon World</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="eeveeshq.png" href="https://web.archive.org/web/2010/http://www.eeveeshq.com">Eevee&#x27;s HQ</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="eeveesmansion.jpg" href="https://web.archive.org/web/2010/http://em.jenviousity.com/index.php">Eevee&#x27;s Mansion</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="eeveevalley.png" href="https://web.archive.org/web/2010/http://eevee-valley.eeveeshq.com/">Eevee Valley</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="floatzel.net.gif" href="https://web.archive.org/web/2010/http://www.floatzel.net">Floatzel.net</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="flygonhollow.png" href="https://web.archive.org/web/2010/http://flygon-hollow.co.cc/">Flygon Hollow</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="nickpkmnsite.png" href="https://web.archive.org/web/2010/http://pokemonfan18.wingsketcher.com">Nick&#x27;s Pokémon Site</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="pikachuscorner.png" href="https://web.archive.org/web/2010/http://pikachuscorner.x10hosting.com/Index.php">Pikachu&#x27;s Corner</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="piplupprincess.jpg" href="https://web.archive.org/web/2010/http://piplup-princess.freehostia.com/">Piplup Princess</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="pkmnbattledome.png" href="https://web.archive.org/web/2010/http://pokedome.co.cc/">Pokémon Battle Dome</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="pokesource.png" href="https://web.archive.org/web/2010/http://pokesource.eeveeshq.com">PokeSource</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="shadowpokes.png" href="https://web.archive.org/web/2010/http://www.shadowpokes.eeveeshq.com/">Shadow Pokes</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="sutaratio.gif" href="https://web.archive.org/web/2010/http://suta-raito.com/">Suta Raito</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="tcod.gif" href="http://www.dragonflycave.com/">The Cave of Dragonflies</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="sunshrine.png" href="https://web.archive.org/web/2010/http://sunshrine.eeveeshq.com">The Sun Shrine</a><br>
<a class="nav affie" target="_blank" rel="noopener" data-img="umbreonpalace.png" href="https://web.archive.org/web/2010/http://www.umbreonspalace.theforestmanor.com/">Umbreon&#x27;s Palace</a><br>
<p class="affie-note">Most of these sites are gone now; links open archived copies.</p>
<p class="category">Partner Sites</p>
<ul>
<li><a target="_blank" rel="noopener" href="https://web.archive.org/web/2010/http://pichusworld.net"><img src="images/buttons/affiliates/pichusworld.gif" alt="Pichu's World"></a></li>
<li><a target="_blank" rel="noopener" href="http://pokedexonline.com/index.php"><img src="images/buttons/affiliates/pokedexonline.gif" alt="Pokédex Online"></a></li>
</ul>
<p class="category">Clubs</p>
<ul>
<li><a target="_blank" rel="noopener" href="https://web.archive.org/web/2010/http://www.witch-hunter.net/pikachu/"><img src="images/buttons/100x50-3.gif" alt="Pikachu fan club"></a></li>
</ul>
`;

var SHARED_FOOTER = `
<p>All written content is &copy; Pikachu's Hideaway 2010 to its respective owners, unless otherwise stated. Previous Pikachu's Hideaway content (versions 1.0, 2.0, 3.0, 4.0, and 5.0) is &copy; Pikachu's Hideaway 2004-2007 to Clio and Pinkie. Pikachu's Hideaway is a fan site for Pok&eacute;mon and is not affiliated with Nintendo or Game Freak. Pok&eacute;mon is &copy; Nintendo/Game Freak 1995-2010. Apple, Mac, OS X, Mac software, and the Apple logo are trademarks of Apple.</p>
<p>Layout created by <a href="https://web.archive.org/web/2010/http://pichusworld.net">Pinkie Pichu</a> (based on <a href="http://www.dragonflycave.com">Butterfree's template</a>). Restored in 2026.</p>
`;

// ---- Nothing below needs changing. -----------------------------------------
(function () {
  // This file is in layout/, so the site's top folder is one level up.
  var root = new URL('..', document.currentScript.src);
  var outside = /^([a-z][a-z0-9+.-]*:|#|\/)/i;  // http:, mailto:, #top, /path
  function fill(selector, html) {
    var box = document.querySelector(selector);
    if (!box) return;
    var t = document.createElement('template');
    t.innerHTML = html;
    t.content.querySelectorAll('[href], [src]').forEach(function (el) {
      ['href', 'src'].forEach(function (attr) {
        var url = el.getAttribute(attr);
        if (url && !outside.test(url)) el.setAttribute(attr, new URL(url, root).href);
      });
    });
    box.replaceChildren(t.content);
  }
  fill('p.marquee', SHARED_MARQUEE);
  fill('#leftmenu', SHARED_MENU);
  fill('#rightmenu', SHARED_SIDEBAR);
  fill('#footer', SHARED_FOOTER);
})();
