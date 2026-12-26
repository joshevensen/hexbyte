/* Fifty colorways, in hand-dyed colors. */
const dyes = [
  "#d81e7c",
  "#4c6b2f",
  "#b5672d",
  "#7a4a86",
  "#33557f",
  "#c98a2b",
  "#9a3f2a",
  "#7d8f3a",
  "#8a2f45",
  "#4a3f8f",
  "#2f7d78",
  "#d9a441",
];
document
  .querySelectorAll(".sq")
  .forEach(
    (e) =>
      (e.innerHTML = Array.from(
        { length: 50 },
        (_, i) => `<i style="--c:${dyes[(i * 7 + ((i / 10) | 0) * 3) % 12]}"></i>`,
      ).join("")),
  );
