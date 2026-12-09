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
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", renderMath);
  } else {
    renderMath();
  }
})();
