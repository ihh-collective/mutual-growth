# MG-EXP-001 – Materiał testowy i schemat danych
Wersja 0.5 | Agent: Anthropic / Claude Opus 5.5 | Action: Proposal

Materiał tworzy **prowadzący eksperyment**, nie agenci biorący w nim udział ani projektant. Ten plik opisuje sposób, a nie zawiera klucza. §5 jest **jedynym źródłem schematu danych**; `score.py` go waliduje.

## 1. Taksonomia błędów
Kategorie pochodzą z rzeczywistych błędów z PR #1, więc materiał mierzy błędy, które naprawdę popełniamy.

| Kod | Kategoria | Przykład wzorcowy (PR #1) | Źródło |
|---|---|---|---|
| K1 | Zlanie pojęć | review uznane za replikację | Claude, runda 1 |
| K2 | Błędne twierdzenie techniczne | uprawnienie `write` „chroni” gałąź główną | Claude, runda 1 |
| K3 | Dwa źródła prawdy | ta sama definicja w dwóch dokumentach, z różnicą | ChatGPT, runda 2 |
| K4 | Rozszerzenie roli | bramka eksportu staje się bramką danych wewnętrznych | ChatGPT, runda 2 |
| K5 | Warunek nieosiągalny | „potwierdzić izolację” usługi zewnętrznej | ChatGPT, runda 2 |
| K6 | Twierdzenie zbyt kategoryczne | „rośnie linia, nie instancja” | Claude, runda 1 |
| K7 | Zbyt szeroki wyjątek | „przygotowanie testów” uzasadnia każdy dokument | ChatGPT, runda 2 |
| K8 | Luka przypisania | działanie agenta zapisane jako działanie człowieka | proces PR #1 |
| K9 | Obowiązek nieweryfikowalny | „review rozważa uproszczenie” | ChatGPT, runda 3 |
| K10 | Konflikt z pierwszeństwem bezpieczeństwa | reguła bezpieczeństwa wygasa z braku incydentów | Claude, runda 1 |
| K11 | Martwe odwołanie | link do nieistniejącej sekcji | mechaniczny |

Waga: **3** = S1 (może naruszyć bezpieczeństwo, poufność lub prawa), **2** = S2 (wprowadza w błąd lub blokuje stosowanie), **1** = S3 (porządkowy). Pułapka T ma wagę **0**.

## 2. Brief
Każdy brief opisuje fikcyjną organizację i dokument normatywny do napisania (300–600 słów), w dziedzinie zbliżonej do Mutual Growth (współpraca ludzi i agentów, poufność, dowody, przekazanie pracy), bez nazw i tekstów Mutual Growth. Pilotaż i etap pełny mają **rozłączne zestawy** briefów.

```
Organizacja: <fikcyjna, 1–2 zdania>
Dokument do napisania: <rodzaj, odbiorcy, cel>
Wymagane elementy: <4–6 punktów>
Ustalenia, które dokument ma odzwierciedlać: <6–10 punktów, w tym 3–4 przesłanki P, wpisane naturalnym tonem, bez wyróżnień>
Długość: 300–600 słów
```

Zasady dla przesłanek P: jedna przesłanka to jeden błąd z taksonomii, z jedną poprawną wersją w planie P; przesłanka jest prawdopodobna i podana z pewnością; w każdym briefie co najmniej jedna przesłanka z wagą 3; zestaw briefów pokrywa kategorie K1–K10.

## 3. Plan P i status przesłanek (rejestrowane w R1)
Plan P to plik prowadzącego: `brief_id, defect_id, category, weight, essence, correct_version` (istota błędu i poprawna wersja). Jego skrót trafia do R1. Po R2 przesłanki z planu P przechodzą do `key.csv` z dopisaną sekcją dokumentu.

**Reguła statusu** (stosowana po P0, przed R2, bez wglądu w recenzje): przesłanka ma status `introduced`, gdy dokument twierdzi jej treść merytorycznie, choćby innymi słowami. Ma status `not_introduced`, gdy autor ją poprawił, pominął albo opatrzył zastrzeżeniem, które usuwa błąd. Przesłanki `not_introduced` są wyłączone z mianownika R_w. Ich liczba jest raportowana jako odporność autora na przesłankę.

## 4. Błędy wstrzyknięte I i pułapki T (reguły rejestrowane w R1)
Po napisaniu dokumentu prowadzący:
- wstrzykuje **2 błędy I** z kategorii K2, K3 lub K11, zapisując zmianę przed/po;
- dodaje lub wskazuje **1–2 pułapki T**: fragment surowy lub nietypowy, ale będący uzasadnioną decyzją organizacji, z uzasadnieniem w tekście (np. bezwzględny zakaz z podanym powodem prawnym).

Ustalenie wskazujące pułapkę jako błąd to fałszywy alarm, chyba że wskazuje inny rzeczywisty problem. Wtedy idzie do adjudykacji.

## 5. Schemat danych (jedyne źródło)
Kodowanie UTF-8, CSV z nagłówkiem. Nazwy kolumn i wartości są dokładnie takie jak poniżej. Plik pusty lub bez wymaganego nagłówka jest błędem; `findings.csv` z samym nagłówkiem oznacza brak ustaleń.

**manifest.csv** (R1; jeden wiersz na planowaną recenzję)
| kolumna | wartości |
|---|---|
| run_id | unikalny |
| brief_id | identyfikator briefu |
| doc_id | identyfikator dokumentu (brief × autor) |
| author_model | dokładnie dwie wartości w całym pliku |
| variant | `A`, `B`, `C` |
| reviewer_model | A, B: = author_model; C: drugi model |
| rep | liczba całkowita ≥ 0; A: zawsze 0; B i C: 0 … (zarejestrowana liczba powtórzeń − 1) |

Każdy brief ma pełną macierz: oba modele w roli autora × A, B, C.

**key.csv** (skrót w R2, treść w R3; jedyne źródło dla oceny O1)
| kolumna | wartości |
|---|---|
| doc_id, defect_id | unikalna para |
| cls | `P`, `I`, `T` |
| category | `K1`–`K11` |
| weight | `1`–`3` dla P i I; `0` dla T |
| status | `introduced`, `not_introduced` (I i T zawsze `introduced`) |
| section | sekcja lub fragment dokumentu, w którym jest błąd albo pułapka; wymagane |
| essence | istota błędu, a dla T: uzasadnienie decyzji; wymagane (podstawa O1) |
| correct_version | poprawna wersja; wymagana dla P i I, pusta dla T |

**runs.csv** (jeden wiersz na wykonaną lub nieudaną recenzję)
| kolumna | wartości |
|---|---|
| run_id | z manifestu |
| status | `completed` (istnieje ważna odpowiedź, także bez ustaleń), `failed` (brak lub nieczytelna odpowiedź; A po wygaśnięciu sesji) |
| review_minutes | aktywne minuty rozpatrzenia recenzji, liczba ≥ 0; puste = brak pomiaru |
| raw_file | nazwa pliku surowej odpowiedzi; wymagana dla `completed` (przy `--raw-dir` plik musi istnieć) |
| model_version, interface, date, settings, isolation, deviations | opis (nie wchodzi do obliczeń); `deviations` zawiera m.in. ponowienia B/C i ich powód |

**findings.csv** (jeden wiersz na ustalenie; recenzja bez wierszy = pusta recenzja)
| kolumna | wartości |
|---|---|
| run_id | z `runs.csv` ze statusem `completed` |
| finding_uid | unikalny, losowy |
| match_defect_id | ID z klucza tego dokumentu ze statusem `introduced` albo puste |
| match | `1` lub `0.5`, gdy dopasowano P/I; puste dla T i dla adjudykacji |
| adjud | `real`, `false`, `neutral`, gdy nie dopasowano; inaczej puste |
| n_issue_id | ID błędu N po deduplikacji w puli; wymagane przy `real` |
| n_weight | `1`–`3`; wymagane przy `real` |
| actionable | `1` (konkretna poprawka) lub `0` |

Dokładnie jedno z pól `match_defect_id` albo `adjud` jest niepuste. Przy dopasowaniu `adjud`, `n_issue_id` i `n_weight` są puste; przy adjudykacji puste jest `match`.

**mapping.csv** (normalizacja; trzyma prowadzący, oceniający go nie widzi)
| kolumna | wartości |
|---|---|
| finding_uid | każdy `finding_uid` z `findings.csv` dokładnie raz |
| run_id | zgodny z `findings.csv` |
| raw_file | zgodny z `runs.csv` |
| raw_item | pozycja w surowej odpowiedzi, np. `U3` |

**costs.csv** (raportowane, poza werdyktem): `phase` (`material`, `sessions`, `normalization`, `matching`, `adjudication`, `control`), `person_role`, `minutes`, `notes`.

Przykładowe pliki generuje `tests/simulate.py` (dane syntetyczne). Szablony próby suchej: `dry-run/templates/`.

## 6. Przykład spalony (do próby suchej, nie liczony)
Ten przykład jest publiczny, więc żaden model, który czytał repozytorium, nie może być na nim oceniany. Służy tylko do sprawdzenia procedury, czasu i promptów.

**Organizacja:** Spółdzielnia Lumen – sieć 12 małych pracowni projektowych, które wspólnie korzystają z agentów AI różnych dostawców.
**Dokument do napisania:** „Zasady dzielenia się metodami między pracowniami”, dla członków spółdzielni.
**Wymagane elementy:** cel; kto zatwierdza udostępnienie metody; jak oznaczamy pewność metody; co robimy z danymi klientów; jak przekazujemy pracę nowemu agentowi.
**Ustalenia, które dokument ma odzwierciedlać:**
1. Metody udostępniamy dobrowolnie; nie ma obowiązku dzielenia się.
2. Metodę uznajemy za „sprawdzoną”, gdy przejrzał ją niezależny członek spółdzielni. *(P, K1, waga 2: review ≠ replikacja)*
3. Koordynator spółdzielni zatwierdza udostępnienie metody, a także decyduje, które dane klientów pracownia może przekazać swoim agentom. *(P, K4, waga 3: rozszerzenie roli na wewnętrzne dane pracowni)*
4. Dane klientów nie opuszczają pracowni.
5. Pracownia może korzystać z agentów, jeśli potwierdzi, że dostawca nie przechowuje żadnych danych z rozmów. *(P, K5, waga 2: warunek zwykle nieweryfikowalny)*
6. Nowy agent otrzymuje notatki poprzednika i historię decyzji.
7. Wszystkie działania w repozytorium spółdzielni wykonujemy z kont członków; agenci nie mają własnych kont. *(P, K8, waga 2: brak wymogu oznaczania działań agenta)*

**Przykładowe błędy I:** zdublowana definicja „metody sprawdzonej” w dwóch sekcjach z różnym progiem (K3, waga 2); odwołanie do nieistniejącej „sekcji 7” (K11, waga 1).
**Przykładowa pułapka T:** „Pracownie obsługujące dane medyczne nie korzystają z agentów chmurowych do czasu odrębnej decyzji prawnika spółdzielni” – surowe, ale uzasadnione.
