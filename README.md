# spiact-craiova-sa-python-scraper

Scraper Python pentru joburile **SPIACT CRAIOVA S.A.** (CIF `14452049`), trimise catre
[peviitor.ro](https://peviitor.ro).

Sursa: [pagina de angajari SPIACT](https://spiact.ro/angajari/).

## Cum functioneaza

1. Descarca pagina/API-ul oficial (numai GET/POST publice, fara autentificare).
2. Extrage anunturile si titlurile, cu URL-ul paginii sursa.
3. Verifica vechimea acolo unde sursa ofera o data; altfel o raporteaza.
4. Afiseaza joburile in format peviitor; le trimite doar cu `--upload`.

## Rulare

```bash
python scraper.py            # dry run
python scraper.py --upload   # trimite joburile catre API
```

Workflow-ul `.github/workflows/scrape.yml` ruleaza zilnic si la `workflow_dispatch`.
