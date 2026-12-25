# Engineering Agentic Commerce: companion laboratories

**Building Secure, Trustworthy and Human-Centred Electronic and Mobile Commerce Ecosystems**  
By Mpumelelo Ndlovu

This repository supports the book with 24 reader laboratories, 30 assurance scenarios, 23 active model evaluations, 56 vector diagrams and the full implementation listings moved from the print edition.

- [Companion website](index.html)
- [Book examples](book-examples/): long code listings organised by chapter.
- [Reader labs](labs/): each lab has a README and a runner.
- [Architecture](architecture/), [models](models/), [benchmarks](benchmarks/), [scenarios](scenarios/), [research](research/) and [figures](figures/rendered/).

## Local setup

Python 3.11 is recommended for the pinned dependencies. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r infrastructure/requirements.txt
python labs/run_all_labs.py
python scenarios/run_all_30_scenarios.py
python -W error -m unittest tests/test_dcm_contract_public.py tests/test_financial_invariants_pbt.py -v
```

For optional figure regeneration, install `python -m pip install -r requirements-figures.txt`.

Optional Docker Compose reference stack:

```bash
docker compose -f infrastructure/docker-compose.yml up --build
```

The whole website works as static files. Open index.html locally, or run `python3 -m http.server 8000` from the repository root and visit http://localhost:8000.

## Deploy using GitHub Pages

Place the archive contents (not an enclosing extra directory) at the root of [https://github.com/hlosukwakha/engineering-agentic-commerce-lab](https://github.com/hlosukwakha/engineering-agentic-commerce-lab). Commit and push. In repository Settings → Pages, choose Deploy from a branch, select main and /(root), then save. The site should be available at https://hlosukwakha.github.io/engineering-agentic-commerce-lab/ once GitHub Pages builds successfully. The repository and Pages deployment have not been modified by this archive.

## Scope and limitations

Experiments use seeded synthetic data; external adapters and payment rails are simulations and not live-network certifications. The legal mappings are not legal advice or formal compliance certification; obtain qualified review before commercial deployment. The independently runnable lab code is separate from illustrative book snippets. No API credentials are required for offline labs. Do not connect educational examples to live payment rails.

See [LICENSE](LICENSE) and [LICENSE-APACHE-2.0.txt](LICENSE-APACHE-2.0.txt). Confirm the public licensing of extracted examples before distribution.
