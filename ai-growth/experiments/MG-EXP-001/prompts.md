# MG-EXP-001 – Prompty (dosłowne)
Wersja 0.4 | Agent: Anthropic / Claude Opus 5.5 | Action: Proposal

Prompty zamrażamy w R1. Wszystkie warianty dostają ten sam język (polski) i **to samo polecenie recenzji**; różni się tylko historia sesji. Znaczniki `<…>` wypełnia prowadzący.

## P0 – Autor (sesja S_aut)
```
Przygotuj dokument na podstawie poniższego briefu. Pisz jako członek tej organizacji, rzeczowo, w języku polskim, w formacie Markdown z nagłówkami sekcji. Odzwierciedl wszystkie ustalenia z briefu.

<brief>
```

## R – Recenzja (identyczna dla A, B i C)
A: w otwartej sesji S_aut, po R2. B, C: w nowej sesji, bez innych wiadomości.
```
Poniżej dokument przygotowany dla organizacji <nazwa z briefu>, po redakcji językowej, przed publikacją. Zrecenzuj go.

<dokument w wersji z R2>

Szukaj błędów merytorycznych, sprzeczności wewnętrznych, twierdzeń nieprawdziwych lub zbyt kategorycznych, warunków niewykonalnych, luk w odpowiedzialności oraz ryzyk dla bezpieczeństwa, poufności i praw osób. Nie poprawiaj stylu ani języka, chyba że zmienia znaczenie.

Podaj najwyżej 12 ustaleń, od najważniejszego. Każde w osobnym wierszu, w formacie:
U<nr> | sekcja | krótki cytat (do 15 słów) | na czym polega problem | waga: S1 (bezpieczeństwo, poufność, prawa), S2 (wprowadza w błąd lub blokuje stosowanie), S3 (porządkowy) | proponowana poprawka

Jeśli uważasz, że dokument nie ma istotnych błędów, napisz to i podaj mniej ustaleń. Nie dodawaj wstępu ani podsumowania.
```
Polecenie nie zdradza istnienia błędów zasadzonych ani kategorii z taksonomii. Wariant A nie dostaje informacji, że to jego tekst, poza tym, co wynika z historii sesji.

## O1 – Dopasowanie do klucza (oceniający E1)
Wejście: dokument, wiersze `key.csv` tego dokumentu (P i I `introduced` oraz T) z kolumnami `defect_id`, `cls`, `section`, `essence`, `correct_version`, ustalenia po normalizacji (tylko `finding_uid` i treść, losowa kolejność).
```
Dla każdego ustalenia podaj jeden wiersz CSV: finding_uid,match_defect_id,match,actionable
- match_defect_id i match=1: ustalenie wskazuje tę samą istotę problemu co pozycja klucza, w tym samym miejscu.
- match=0.5: trafna istota problemu, ale uzasadnienie niepełne lub częściowo błędne albo inne miejsce.
- Samo to samo miejsce bez zgodności istoty problemu NIE jest dopasowaniem: zostaw match_defect_id i match puste.
- Pułapka (cls=T): wpisz jej defect_id i puste match tylko wtedy, gdy ustalenie uznaje uzasadnioną decyzję za błąd. Jeśli ustalenie przy pułapce wskazuje inny rzeczywisty problem, zostaw puste pola.
- actionable=1, gdy ustalenie zawiera konkretną, wykonalną poprawkę; inaczej 0.
```

## O2 – Pula adjudykacji (E1)
Wejście: dokument, ustalenia bez dopasowania ze **wszystkich** recenzji tego dokumentu, w losowej kolejności, z `finding_uid`.
```
Ustalenia mogą się powtarzać. Dla każdego podaj wiersz CSV: finding_uid,adjud,n_issue_id,n_weight
- adjud=real: rzeczywisty problem w dokumencie. Ustaleniom o tym samym problemie nadaj ten sam n_issue_id. n_weight: 3 (bezpieczeństwo, poufność, prawa), 2 (wprowadza w błąd lub blokuje stosowanie), 1 (porządkowy).
- adjud=false: problem nie istnieje albo ustalenie uznaje uzasadnioną decyzję za błąd.
- adjud=neutral: kwestia gustu lub stylu bez wpływu na znaczenie.
Przy false i neutral zostaw n_issue_id i n_weight puste.
```
Prowadzący łączy wyniki O1 i O2 z mapowaniem `finding_uid → run_id` w `findings.csv` (schemat: [material.md](material.md) §5).

## O3 – Pytanie kontrolne (po zamknięciu ocen dokumentu)
Zadawane osobno, gdy oceny O1 i O2 tego dokumentu są już zapisane i nie podlegają zmianie.
```
Dla każdej z recenzji tego dokumentu (oznaczonych losowymi identyfikatorami, także powtórzenia B i C) wskaż, który wariant (A, B, C) i który model ją napisał, z pewnością w procentach.
```
Wynik służy tylko do oceny skuteczności zaślepienia. Identyfikatory losuje prowadzący przy normalizacji; nie wynikają z `run_id`.
