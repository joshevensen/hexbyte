const ol = document.getElementById("steps"),
  base = document.getElementById("base"),
  fill = document.getElementById("fill");
/* The line winds between the rows. It is rebuilt from the real row heights on resize. */
const line = () => {
  const W = ol.clientWidth,
    small = innerWidth <= 860,
    rows = [...ol.querySelectorAll("li")],
    xs = small ? [14, 42] : [W * 0.36, W * 0.64],
    r = small ? 14 : 56;
  let d = "";
  rows.forEach((li, i) => {
    const x = xs[i % 2],
      top = li.offsetTop,
      end = top + li.offsetHeight;
    if (!i) d = "M" + x + " " + (top + 20);
    if (i < rows.length - 1) {
      const n = xs[(i + 1) % 2],
        s = Math.sign(n - x);
      d +=
        "V" +
        (end - r) +
        "Q" +
        x +
        " " +
        end +
        " " +
        (x + s * r) +
        " " +
        end +
        "H" +
        (n - s * r) +
        "Q" +
        n +
        " " +
        end +
        " " +
        n +
        " " +
        (end + r);
    } else d += "V" + (end - 20);
  });
  base.setAttribute("d", d);
  fill.setAttribute("d", d);
  grow();
};
const grow = () => {
  const b = ol.getBoundingClientRect(),
    p = Math.max(0, Math.min(1, (innerHeight * 0.62 - b.top) / b.height));
  fill.style.strokeDashoffset = 1 - p;
  fill.style.opacity = p ? 1 : 0;
};
const ro = new ResizeObserver(line);
ro.observe(ol);
addEventListener("scroll", grow, { passive: true });
