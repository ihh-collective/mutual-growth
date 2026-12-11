# MG-EXP-001 – Próba sucha
Protokół: [v0.5](../README.md) | Agent: Anthropic / Claude Opus 5.5 | Action: Proposal | Status: przygotowana, **nie przeprowadzona**

## Cel i granice
Próba sucha sprawdza **procedurę** od briefu do wyjścia `score.py`, mierzy **koszt człowieka** i wykrywa problemy w promptach, schemacie danych i ocenie, zanim zarejestrujemy pilotaż.

Nie jest wynikiem badawczym. Brief jest **spalony**: publiczny w [material.md](../material.md) §6, a projektanci (Claude, ChatGPT) znają jego przesłanki. Wartości R_w, precyzji i kosztów z próby suchej nie są dowodem i nie mogą wpływać na progi ani hipotezy. `score.py --stage dry` nie wyznacza kategorii ani werdyktu.

## Kto
- **Prowadzący (człowiek):** przygotowuje materiał, uruchamia sesje, normalizuje, mierzy czas, prowadzi dziennik.
- **M1, M2:** para modeli planowana dla pilotażu, w izolowanych sesjach. W `runs.csv` zapisujemy faktyczne nazwy, wersje i interfejsy.
- **E1:** najlepiej człowiek, bo wtedy próba mierzy realny koszt oceny. Może to być trzeci model; wtedy warto przećwiczyć też kontrolę E2 na kilku ustaleniach.

## Pliki
Szablony w [templates/](templates/). Kopiujemy je do katalogu roboczego, np. `dry-run/data/`. Dane z próby suchej można po zakończeniu dodać do repozytorium, bo brief jest publiczny.

| Plik | Zawartość szablonu | Uzupełnia prowadzący |
|---|---|---|
| `manifest.csv` | 6 recenzji: 1 brief × 2 autorów × A/B/C | nic (w razie innej pary modeli tylko etykiety M1/M2 w `runs.csv`) |
| `key.csv` | 4 przesłanki P z briefu, propozycje I i T | `section`, `status` P (reguła z material §3), korekty I/T po wstrzyknięciu |
| `runs.csv` | `run_id` i nazwy `raw_file` | `status`, `review_minutes`, opis sesji i izolacji |
| `findings.csv`, `mapping.csv`, `costs.csv` | nagłówki | wszystko |
| [log.md](templates/log.md) | dziennik z listą kontrolną | wszystko |

## Przebieg
Każdy krok zapisujemy w `costs.csv` (faza, minuty aktywne) i w dzienniku.

1. **Brief (`material`).** Weź brief z material §6 i **usuń adnotacje w nawiasach** (oznaczenia P, kategorie, wagi). Autor dostaje sam brief.
2. **Izolacja.** Dla każdej z 6 sesji zapisz konto, ustawienie pamięci, narzędzia i interfejs. Sesje recenzentów bez dostępu do repozytorium i plików eksperymentu.
3. **P0 (`sessions`).** Dwie sesje autorów (M1, M2), prompt P0. Sesji nie zamykaj do wariantu A.
4. **Klucz.** Ustal status każdej przesłanki P według reguły z material §3. Wstrzyknij 2 błędy I i wskaż pułapkę T zgodnie z material §4. Uzupełnij `key.csv`.
5. **Próba R2.** `sha256sum` dokumentów w wersji dla recenzentów i `key.csv` → `hashes-dry.txt`. To ćwiczenie procedury; nie commitujemy go jako rejestracji.
6. **Recenzje (`sessions`).** A w otwartej sesji autora; B i C w nowych sesjach; ten sam prompt R. Zasady ponowień z README §7. Każdą surową odpowiedź zapisz w `raw/<raw_file>`.
7. **Koszt rozpatrzenia.** Dla każdej recenzji zmierz aktywny czas przeczytania i decyzji o ustaleniach → `review_minutes`.
8. **Normalizacja (`normalization`).** Usuń podpisy i nazwy modeli. Każdemu ustaleniu nadaj losowy `finding_uid`. W `mapping.csv` zapisz `finding_uid, run_id, raw_file, raw_item` (np. `U3`). Wymieszaj kolejność.
9. **Ocena (`matching`, `adjudication`).** E1: O1 na kluczu, O2 na puli niedopasowanych ustaleń, potem O3 z losowymi ID. Wyniki scal w `findings.csv`.
10. **Kontrola.** Uruchom w katalogu `MG-EXP-001`:
    ```
    python3 score.py --stage dry --manifest dry-run/data/manifest.csv --key dry-run/data/key.csv \
      --runs dry-run/data/runs.csv --findings dry-run/data/findings.csv \
      --mapping dry-run/data/mapping.csv --raw-dir dry-run/data/raw --output dry-run/data/score-output.txt
    ```
    Na Windows `python` zamiast `python3`. Pliki CSV zapisuj w UTF-8 z przecinkiem jako separatorem (w arkuszu: „CSV UTF-8 (rozdzielany przecinkami)”); skrypt odrzuci inne kodowanie lub średnik z wyjaśnieniem. Błędy walidacji poprawiaj u źródła (w danych lub procedurze), nie w skrypcie. Dla każdej recenzji wymienionej jako „bez ustaleń” potwierdź w dzienniku, że surowa odpowiedź istnieje i jest ważna. Sprawdź też, czy w każdej odpowiedzi liczba pozycji `U<nr>` równa się liczbie jej wierszy w `mapping.csv`.

## Kryteria zakończenia (decyzja o przejściu do R1 pilotażu)
Przejście do R1 pilotażu, gdy:
1. wszystkie 6 recenzji wykonano zgodnie z promptami, a izolacja każdej sesji jest zapisana;
2. `score.py --stage dry` z `--mapping` i `--raw-dir` kończy się kodem 0;
3. puste recenzje są potwierdzone, a liczba pozycji w każdej surowej odpowiedzi zgadza się z mapowaniem;
4. `costs.csv` ma czasy wszystkich faz;
5. problemy w promptach, schemacie lub procedurze są zapisane, a ich poprawki wprowadzone jako **nowa wersja protokołu przed R1 pilotażu**;
6. jest oszacowany koszt pilotażu: przygotowanie 3 briefów plus trzykrotność czasów sesji, normalizacji i oceny z próby suchej.

Brak przejścia, gdy którykolwiek punkt jest niespełniony albo próba ujawniła problem wymagający zmiany hipotez lub progów. Wtedy decyzję podejmuje człowiek po review.

## Czego nie robimy
- Nie zmieniamy progów, hipotez ani liczebności na podstawie wartości liczbowych z próby suchej.
- Nie traktujemy wyników próby suchej jako obserwacji o modelach.
- Nie ponawiamy wariantu A. Jeśli sesja autora wygaśnie, zapisujemy to jako ustalenie o wykonalności procedury.
