// SEG+ Decrapifier, Safari only: makes sure extras.js runs in the page itself.
// Newer Safari honours "world": "MAIN" in the manifest and this does nothing.
// Older Safari ignores it, so extras.js is added to the page as a script tag.
(() => {
  const api = globalThis.browser || globalThis.chrome;
  const root = document.documentElement;
  setTimeout(() => {
    if (root.hasAttribute("data-segfix-main")) return;
    try {
      const s = document.createElement("script");
      s.src = api.runtime.getURL("extras.js");
      s.onload = () => s.remove();
      (document.head || root).appendChild(s);
    } catch (e) {}
  }, 400);
})();
