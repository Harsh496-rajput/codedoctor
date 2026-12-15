# CodeDoctor

Help Python learners review common code-quality patterns without executing submitted code.

## Overview and existing setup

Python AST static analyzer with Flask API, lime/charcoal 3D editor and persistent theme. Supports syntax, mutable defaults, bare exceptions, long functions, dynamic execution and line length checks. Never executes submitted code.

Deploy on Vercel using included config. Install requirements and run `python -m unittest discover -s tests`. Use `vercel dev` locally.

Python only; heuristic checks, no automatic fixes or comprehensive security analysis. Source is transmitted to server. No account or storage required.

## Technology stack

Python, Flask, Python AST, HTML/CSS/JavaScript.

## System architecture

```mermaid
flowchart TD
    N0["Enter Python source"] --> N1
    N1["Flask analysis endpoint"] --> N2
    N2["Syntax parse with AST"] --> N3
    N3["Static heuristic checks"] --> N4
    N4["Display findings"]
```

## Application workflow

```mermaid
flowchart LR
    N0["Paste a trusted sample snippet"] --> N1
    N1["Submit source for analysis"] --> N2
    N2["Parse syntax and inspect AST"] --> N3
    N3["Report potential patterns"] --> N4
    N4["Review findings and fix manually"]
```

## How to use

1. Paste a trusted sample snippet.
2. Submit source for analysis.
3. Parse syntax and inspect AST.
4. Report potential patterns.
5. Review findings and fix manually.

## Project structure

```text
codedoctor/
├── README.md
├── api
├── public
├── requirements.txt
├── tests
└── vercel.json
```

## Suggested verification checklist

- [ ] Try valid Python and a syntax error.
- [ ] Test a mutable default or long function.
- [ ] Confirm source is analyzed rather than executed.
- [ ] Run python -m unittest discover -s tests.

This is a reproducible checklist for local verification; the documentation update does not claim that these tests were executed.

## Repository and portfolio

[Source code](https://github.com/Harsh496-rajput/codedoctor) · [Harsh Raj portfolio](https://www.harshrajportfolio.in/)
