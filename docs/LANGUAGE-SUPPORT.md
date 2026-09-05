# IMPRINT Language Support

Source: `LANGUAGE-SUPPORT-MATRIX.md`, `LANGUAGE-ADAPTER-SPEC.md`

IMPRINT-1 includes built-in Tier-1 adapters for eight programming languages.

---

## 🌐 Tier-1 Language Matrix

| Language | Extensions | Static Analysis | Marker Support | Fingerprinting |
| :--- | :--- | :--- | :--- | :--- |
| **Python** | `.py`, `.pyi`, `.pyw` | `ast` + `tokenize` | Comments, Docstrings | Full 5-Layer |
| **C** | `.c`, `.h` | Lexical / Token | Comments (`/* */`, `//`) | Structural & Stylistic |
| **C++** | `.cpp`, `.hpp`, `.cc` | Lexical / Token | Comments | Structural & Stylistic |
| **JavaScript** | `.js`, `.mjs`, `.cjs` | Lexical / Token | JSDoc, Comments | Structural & Stylistic |
| **TypeScript** | `.ts`, `.tsx` | Lexical / Token | JSDoc, Comments | Structural & Stylistic |
| **HTML** | `.html`, `.htm` | Markup parsing | Meta tags, Comments | Structural & Stylistic |
| **CSS** | `.css` | Rule parsing | Comments (`/* */`) | Structural & Stylistic |
| **SQL** | `.sql` | DDL / DML token | Comments (`--`) | Structural & Stylistic |
