(() => {
  function renderMath() {
    if (!window.katex) return;
    for (const element of document.querySelectorAll(".arithmatex")) {
      if (element.querySelector(".katex, .katex-error")) continue;
      const source = element.textContent.trim();
      window.katex.render(source.slice(2, -2), element, {
        displayMode: source.startsWith("\\["),
        output: "htmlAndMathml",
        throwOnError: false,
        trust: false
      });
    }
  }
  // KaTeX breaks inline maths only at top-level relations and operators, so a long tuple or
  // set cannot wrap; one wider than its block scrolls sideways instead of widening the page.
  function fitMath() {
    const wide = [];
    for (const element of document.querySelectorAll(".arithmatex.math-wide")) {
      element.classList.remove("math-wide");
    }
    for (const element of document.querySelectorAll(".arithmatex")) {
      if (element.querySelector(".katex-display")) continue;
      const block = element.parentElement.closest("p, li, dd, td, th, blockquote, div");
      if (block && element.getBoundingClientRect().right > block.getBoundingClientRect().right + 1) {
        wide.push(element);
      }
    }
    for (const element of wide) element.classList.add("math-wide");
  }
  function start() {
    renderMath();
    fitMath();
    let pending = null;
    window.addEventListener("resize", () => {
      cancelAnimationFrame(pending);
      pending = requestAnimationFrame(fitMath);
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
