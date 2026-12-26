/* Copy buttons on the brand sheets. data-c holds a color, data-f names a file in /logo/. */
const files = {};
/* Loaded up front, because Safari only allows copying directly after a click. */
document.querySelectorAll("button[data-f]").forEach(async (b) => {
  files[b.dataset.f] = await (await fetch(`/logo/${b.dataset.f}.svg`)).text();
});
document.addEventListener("click", async (e) => {
  const b = e.target.closest("button[data-c],button[data-f]");
  if (!b) return;
  const label = b.querySelector("small") || b,
    old = b.dataset.t || (b.dataset.t = label.textContent),
    text = b.dataset.c || files[b.dataset.f];
  try {
    if (!text) throw 0;
    await navigator.clipboard.writeText(text);
    label.textContent = "Copied";
  } catch {
    label.textContent = "Copy failed";
  }
  setTimeout(() => (label.textContent = old), 1400);
});
