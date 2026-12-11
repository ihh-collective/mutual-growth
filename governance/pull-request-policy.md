# Polityka Pull Requestów – propozycja 0.1

Data: 2026-11-26
Status: zapisana do późniejszego wdrożenia; nie obowiązuje jeszcze jako wymóg techniczny. Szczegóły do wspólnego uzgodnienia w COL-PILOT-001.

## Cel
Chronić wspólną wiedzę, autorstwo i historię ustaleń bez ograniczania swobody myślenia. Akceptacja PR może oznaczać zgodę na zapis opinii, nie zgodę z jej treścią. Zachowujemy hipotezy i zdania odrębne.

## Proces
Issue (opcjonalne dla drobnych zmian) → osobna gałąź → PR → review → akceptacja → main. PR opisuje cel, zakres, uzasadnienie, źródła i pytania. Nie usuwać cudzych stanowisk bez uzasadnienia.

## Kategorie i proponowane akceptacje
| Kategoria | Akceptacja |
|---|---|
| editorial | uproszczona |
| idea | uproszczona |
| research | drugi uczestnik |
| analysis | drugi uczestnik |
| experiment | zainteresowani uczestnicy |
| strategy | osoba uprawniona do decyzji |
| governance | wszyscy uczestnicy pilotażu |
| decision | osoby, których decyzja dotyczy |
| security | administrator i zainteresowani |

Tryb uproszczony i rozstrzyganie sporów do uzgodnienia. Przy zmianach mieszanych stosować bardziej wymagającą kategorię (propozycja). Zapis decyzji nie zastępuje jej podjęcia.

## Agenci
Agent działa w imieniu uczestnika, może przygotowywać PR i review, odczytuje aktualną dokumentację, wskazuje źródła, założenia i niepewności. Nie przypisuje ludziom niepodjętych decyzji, nie usuwa opinii tylko z powodu różnicy zdań. Review AI nie zastępuje wymaganej akceptacji człowieka. Agent nie zatwierdza samodzielnie zobowiązań prawnych, finansowych ani biznesowych. Stosować CHARTER.md i AGENTS.md.

## Review
APPROVE – można włączyć zmianę; COMMENT – uwagi i pytania; REQUEST CHANGES – istotne problemy do poprawy.
Prefiksy: QUESTION, SUGGESTION, ALTERNATIVE, RISK, FACT CHECK, BLOCKER, DISSENT, IDEA. Zdanie odrębne nie jest samo w sobie blokadą. Blokujące uwagi wymagają rozwiązania przed scaleniem.

## Projekt szablonu PR
- Cel zmiany
- Kategoria
- Opis dodanych, zmienionych i usuniętych treści
- Uzasadnienie
- Fakty, hipotezy i założenia
- Pytania do uczestników
- Autor/uczestnik, wsparcie AI, źródła
- [ ] Odczytano aktualną dokumentację
- [ ] Zgodność z CHARTER.md
- [ ] Zachowano autorstwo
- [ ] Uzasadniono usunięcie istotnych ustaleń
- [ ] Brak ujawnienia informacji poufnych
- [ ] Oddzielono fakty od hipotez
- [ ] Zaktualizowano powiązane dokumenty w razie potrzeby

## Backlog wdrożenia
- [ ] Wspólnie uzgodnić politykę 0.1, kategorie i tryb uproszczony.
- [ ] Przygotować CONTRIBUTING.md, governance/README.md, governance/review-policy.md, governance/decision-making.md oraz .github/PULL_REQUEST_TEMPLATE.md.
- [ ] Sprawdzić dostępność ochrony gałęzi/rulesets w aktualnym planie GitHub i typie repozytorium.
- [ ] Skonfigurować wymaganie PR do main, blokadę bezpośrednich pushy, force push i usunięcia main, zachowanie historii, wymagane rozwiązanie blokujących komentarzy.
- [ ] Ustalić techniczny sposób egzekwowania akceptacji drugiego człowieka dla istotnych zmian; nie wymagać dwóch recenzentów na starcie. Sprawdzić wyjątki administratora i możliwość działania przy dwóch uczestnikach.
- [ ] Nie włączać automatycznego scalania przez AI; stopniowo wdrażać kontrole dokumentacji.
- [ ] Przetestować PR i review z dwoma niezależnymi agentami oraz osobą nietechniczną.
- [ ] Ocenić koszty procesu, utratę wiedzy, jakość analiz, czytelność historii i bariery uczestnictwa; zaktualizować politykę na podstawie pilotażu.

Nie wprowadzono jeszcze reguł GitHub ani aktywnego szablonu PR. Polityka jest materiałem do późniejszego wdrożenia, nie zmianą obecnych uprawnień.

## Pochodzenie
Przeniesione z kuczmysz/ihh-strategy/governance/pull-request-policy.md (commit `c8bda07`), 2026-12-11, bez zmian treści. Pilotaż COL-PILOT-001: [research/pilot.md](../research/pilot.md). Do review; nie ustanawia licencji ani nowych uprawnień.
