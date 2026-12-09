"""Typeset a conservative subset of the library's Unicode mathematical notation."""
import re


SYMBOLS = {
    "−": "-", "×": r"\times ", "·": r"\cdot ", "≠": r"\ne ", "≤": r"\le ",
    "≥": r"\ge ", "≡": r"\equiv ", "⇒": r"\Rightarrow ", "⇔": r"\Leftrightarrow ",
    "→": r"\to ", "↦": r"\mapsto ", "∈": r"\in ", "∉": r"\notin ",
    "∪": r"\cup ", "∩": r"\cap ", "⊆": r"\subseteq ", "∅": r"\varnothing ",
    "∞": r"\infty ", "⋯": r"\cdots ", "…": r"\ldots ", "Σ": r"\sum ",
    "∏": r"\prod ", "′": "'", "π": r"\pi ", "ρ": r"\rho ", "ε": r"\varepsilon ",
    "δ": r"\delta ", "α": r"\alpha ", "β": r"\beta ", "λ": r"\lambda ",
    "Γ": r"\Gamma ", "Δ": r"\Delta ", "Π": r"\Pi ", "Φ": r"\Phi ", "Ψ": r"\Psi ",
    "φ": r"\varphi ", "ℕ": r"\mathbb{N}", "ℤ": r"\mathbb{Z}",
    "½": r"\tfrac{1}{2}", "⌊": r"\lfloor ", "⌋": r"\rfloor ",
    "⌈": r"\lceil ", "⌉": r"\rceil ",
}
SCRIPTS = {
    "_": ("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎", "0123456789+-=()"),
    "^": ("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵏʲⁱ", "0123456789+-=()kji"),
}
FUNCTIONS = {"gcd", "min", "max", "mod", "Per", "Tab", "STab", "Pl", "rev", "ord", "std"}


def tex(expression):
    """Return TeX only for a recognisable formula with no prose tokens."""
    if not re.search(r"[=<>_^≤≥≠≡→∈∉↦₀-₉⁰-⁹]", expression):
        return None
    if any(word not in FUNCTIONS and len(word) > 2 for word in re.findall(r"[a-zA-Z]+", expression)):
        return None
    for operator, (glyphs, ascii_chars) in SCRIPTS.items():
        translation = str.maketrans(glyphs, ascii_chars)
        expression = re.sub(f"[{glyphs}]+", lambda m: operator + "{" + m[0].translate(translation) + "}", expression)
    if re.search(r"[^a-zA-Z0-9\s|=<>^_+\-*/.,:;()[\]{}'" + re.escape("".join(SYMBOLS)) + "]", expression):
        return None

    # Existing braces after a script marker group its operand. Other braces denote sets.
    tokens = re.split(r"([_^]\{[^{}]+\})", expression)
    for i, token in enumerate(tokens):
        if i % 2 == 0:
            token = token.replace("{", r"\{").replace("}", r"\}")
        token = "".join(SYMBOLS.get(char, char) for char in token)
        token = re.sub(r"\b(" + "|".join(sorted(FUNCTIONS)) + r")\b", r"\\operatorname{\1}", token)
        tokens[i] = token
    return "".join(tokens).strip()


SPAN = re.compile(r"(?<![\w*])(?:\*([^*\n]+)\*(?!\*)|`([^`\n]+)`)")


TERM = r"(?:\|[a-z]\||[0-9]+|[A-Za-z]{1,2}[₀-₉]*|[πρεδλ])"
SUM = TERM + r"(?:\s*[+−]\s*" + TERM + r")*"
EQUALITY = re.compile(
    r"(?<![\w{\\$⋯…])" + SUM + r"(?: (?:=|≠|≤|≥|≡) " + SUM + r")+(?![\w+−⋯…_^⁺⁻('′]| +[0-9]| +[A-Za-z][_^]|[.][.])"
)
# Protect links, code, explicit math, and emphasis from the bare-expression pass.
PROTECTED = re.compile(r"(\[[^\n]*?\]\([^)\n]+\)|\x60[^\x60\n]*\x60|\\\([^\n]*?\\\)|\*+[^*\n]*\*+)")


def bare_math(text):
    return EQUALITY.sub(lambda match: r"\(" + tex(match[0]) + r"\)", text)


def typeset(body):
    """Keep existing Markdown and TeX, adding TeX for unambiguous legacy spans."""
    lines = []
    fence = None
    display = None  # the closing delimiter of a display spanning lines
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(```+|~~~+)", line)
        if marker and not display:
            fence = None if fence == marker[1][0] else marker[1][0]
            lines.append(line)
            continue
        if fence or display or "$" in line or r"\(" in line or r"\[" in line:
            lines.append(line)
            if not fence:
                for token in re.findall(r"(?<!\\)\$\$|\\\[|\\\]", line):
                    if display:
                        display = None if token == display else display
                    elif token != r"\]":
                        display = "$$" if token == "$$" else r"\]"
            continue

        def inline(match):
            source = match[1] or match[2]
            math = tex(source)
            if math is None or not re.search(r"\w", source) or ("|" in source and line.startswith("|")):
                return match[0]
            return r"\(" + math + r"\)"

        if (line.startswith("  ") and lines and not lines[-1]) or line.startswith("> "):
            lead = "> " if line.startswith("> ") else ""
            expression = line[2:].strip()
            math = tex(expression)
            if math:
                lines.extend((lead + "$$", lead + math, lead + "$$"))
                continue

        rendered = SPAN.sub(inline, line)
        if not line.startswith(("|", "#")):
            parts = PROTECTED.split(rendered)
            rendered = "".join(part if index % 2 else bare_math(part) for index, part in enumerate(parts))
        lines.append(rendered)
    return "\n".join(lines) + "\n"
