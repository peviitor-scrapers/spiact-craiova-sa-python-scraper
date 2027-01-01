# Update Repo About

`gh repo create` does NOT set any of this. Skipping it is not cosmetic --
the consistency tests hit the GitHub API in CI and FAIL on the very first
push if the topics are missing (test_topics.py).

## Description
Scraper automat pentru locurile de muncă SPIACT CRAIOVA S.A. (CIF: 14452049) — extrage de pe https://spiact.ro/angajari/, validează via ANAF și publică pe peviitor.ro

## Topics (exactly 2, per TOPICS.md)
- job-seeker-ro-spider
- peviitor-ro

## Topics and description
No GitHub Pages site and no homepage URL.
```
gh repo edit <owner>/<repo> --add-topic job-seeker-ro-spider --add-topic peviitor-ro \
  --description "Scraper pentru SPIACT CRAIOVA S.A. - peViitor.ro"
```

## Workflow file
`.github/workflows/scrape.yml`
