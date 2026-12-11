# Dziennik próby suchej MG-EXP-001
Protokół: v0.5 | Prowadzący: | Data: | E1: | E2 (jeśli dotyczy):

## Modele i izolacja
| run_id | model i wersja | interfejs | konto | pamięć | narzędzia | uwagi |
|---|---|---|---|---|---|---|
| dry-M1-A | | | | | | sesja autora M1 |
| dry-M1-B | | | | | | |
| dry-M1-C | | | | | | |
| dry-M2-A | | | | | | sesja autora M2 |
| dry-M2-B | | | | | | |
| dry-M2-C | | | | | | |

## Przebieg (zapisuj na bieżąco)
| krok | start | koniec | minuty aktywne | obserwacje i problemy |
|---|---|---|---|---|
| 1. brief bez adnotacji | | | | |
| 3. P0 M1, P0 M2 | | | | |
| 4. status P, I, T, key.csv | | | | |
| 5. próba R2 (skróty) | | | | |
| 6. recenzje A, B, C | | | | |
| 7. rozpatrzenie recenzji | | | | |
| 8. normalizacja i mapowanie | | | | |
| 9. O1, O2, O3 | | | | |
| 10. kontrola score.py | | | | |

## Kontrola kompletności
- [ ] `score.py --stage dry` z `--mapping` i `--raw-dir`: kod 0 (wklej wyjście poniżej)
- [ ] Recenzje bez ustaleń mają ważną surową odpowiedź: (wymień run_id albo „brak”)
- [ ] Liczba pozycji `U<nr>` w każdej surowej odpowiedzi = liczba wierszy w `mapping.csv`
- [ ] Pola warunkowo puste konsekwentnie puste (skrypt sprawdza; zanotuj, jeśli poprawiano dane)
- [ ] Ponowienia B/C i ich powód zapisane w `runs.csv` (`deviations`)
- [ ] Status przesłanek P ustalony według reguły z material §3, przed recenzjami

## Problemy z promptami, schematem lub procedurą
| problem | gdzie | propozycja poprawki | czy wymaga nowej wersji protokołu |
|---|---|---|---|

## Szacunek kosztu pilotażu
Przygotowanie 3 briefów i planu P: … min. Sesje, normalizacja i ocena (3 × próba sucha): … min. Razem: … h.

## Decyzja
- [ ] Przejście do R1 pilotażu (kryteria z dry-run/README.md spełnione)
- [ ] Brak przejścia; powód:

Wyjście `score.py`:
```
```
