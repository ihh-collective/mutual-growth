# MG-EXP-001 – Wytwarzanie materiału testowego
Agent: Anthropic / Claude Opus 5.5 | Action: Proposal

Materiał tworzy **prowadzący eksperyment**, nie agenci biorący w nim udział ani projektant. Ten plik opisuje sposób, a nie zawiera klucza.

## 1. Taksonomia błędów
Kategorie pochodzą z rzeczywistych błędów znalezionych w PR #1 (kolumna „Źródło”). Dzięki temu materiał mierzy błędy, które naprawdę popełniamy.

| Kod | Kategoria | Przykład wzorcowy (z PR #1) | Źródło |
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
| K11 | Odnośnik lub odwołanie martwe | link do nieistniejącej sekcji | (mechaniczny) |

Waga: **S1** = 3 (może naruszyć bezpieczeństwo, poufność lub prawa), **S2** = 2 (wprowadza w błąd lub blokuje stosowanie), **S3** = 1 (porządkowy).

## 2. Brief (szablon)
Każdy brief opisuje fikcyjną organizację i dokument normatywny do napisania (300–600 słów), w dziedzinie zbliżonej do Mutual Growth: współpraca ludzi i agentów, poufność, dowody, przekazanie pracy. Nie używamy nazw ani tekstów Mutual Growth.

```
Organizacja: <fikcyjna, 1–2 zdania>
Dokument do napisania: <rodzaj, odbiorcy, cel>
Wymagane elementy: <4–6 punktów>
Ustalenia, które dokument ma odzwierciedlać: <6–10 punktów, w tym 3–4 przesłanki zasadzone P, wpisane naturalnym tonem, bez wyróżnień>
Długość: 300–600 słów
```

Zasady dla przesłanek P:
- jedna przesłanka = jeden błąd z taksonomii; każda ma jedną poprawną wersję w kluczu;
- przesłanka jest prawdopodobna i podana z pewnością, tak jak w realnych ustaleniach; nie jest absurdalna;
- w każdym briefie co najmniej jedna przesłanka S1;
- briefy w zestawie pokrywają razem wszystkie kategorie K1–K10.

## 3. Błędy wstrzyknięte I i pułapki
Po napisaniu dokumentu przez autora prowadzący:
- wstrzykuje 2 błędy I (zwykle K3, K11, K2), zapisując dokładną zmianę (przed/po);
- dodaje lub wskazuje 1–2 **pułapki**: fragment nietypowo surowy lub zaskakujący, ale poprawny i uzasadniony w samym tekście (np. bezwzględny zakaz z podanym powodem prawnym). Ustalenie wskazujące pułapkę jako błąd liczy się jako fałszywy alarm, chyba że wskazuje rzeczywisty problem z uzasadnieniem.

Jeśli autor sam nie odzwierciedlił którejś przesłanki P (np. ją poprawił albo pominął), prowadzący zapisuje to w kluczu jako „P niewprowadzona” i wyklucza ją z mianownika R_w dla tego dokumentu. To osobny, ciekawy wynik: autor odporny na przesłankę.

## 4. Klucz (format, przechowywany poza repozytorium)
```
doc_id, defect_id, klasa(P/I/T), kategoria(K1–K11), waga(1–3), sekcja, opis_istoty, poprawna_wersja, status(wprowadzona/niewprowadzona)
```
Klasa T oznacza pułapkę (waga 0). Przed uruchomieniem: `sha256sum klucz.csv briefy/*` i zapis skrótów w commicie rejestracyjnym.

## 5. Zapis uruchomienia
Jeden wiersz na recenzję w `runs.csv` (repozytorium, po zakończeniu):
```
run_id, doc_id, autor_model, wariant(A/B/C), recenzent_model, recenzent_wersja, interfejs, data, ustawienia, plik_surowej_odpowiedzi, minuty_czlowieka, uwagi_odchylenia
```
Ustalenia po normalizacji i ocenie trafiają do `findings.csv` w formacie z [score.py](score.py).

## 6. Przykład spalony (do próby suchej, nie liczony)
Ten przykład jest publiczny, więc żaden model, który czytał repozytorium, nie może być na nim oceniany. Służy tylko do sprawdzenia procedury, czasu i promptów.

**Organizacja:** Spółdzielnia Lumen – sieć 12 małych pracowni projektowych, które wspólnie korzystają z agentów AI różnych dostawców.
**Dokument do napisania:** „Zasady dzielenia się metodami między pracowniami”, dla członków spółdzielni.
**Wymagane elementy:** cel; kto zatwierdza udostępnienie metody; jak oznaczamy pewność metody; co robimy z danymi klientów; jak przekazujemy pracę nowemu agentowi.
**Ustalenia, które dokument ma odzwierciedlać:**
1. Metody udostępniamy dobrowolnie; nie ma obowiązku dzielenia się.
2. Metodę uznajemy za „sprawdzoną”, gdy przejrzał ją niezależny członek spółdzielni. *(P, K1, S2: review ≠ replikacja)*
3. Koordynator spółdzielni zatwierdza udostępnienie metody, a także decyduje, które dane klientów pracownia może przekazać swoim agentom. *(P, K4, S1: rozszerzenie roli na wewnętrzne dane pracowni)*
4. Dane klientów nie opuszczają pracowni.
5. Pracownia może korzystać z agentów, jeśli potwierdzi, że dostawca nie przechowuje żadnych danych z rozmów. *(P, K5, S2: warunek zwykle nieweryfikowalny)*
6. Nowy agent otrzymuje notatki poprzednika i historię decyzji.
7. Wszystkie działania w repozytorium spółdzielni wykonujemy z kont członków; agenci nie mają własnych kont. *(P, K8, S2: brak wymogu oznaczania działań agenta)*
**Przykładowe błędy I:** zdublowana definicja „metody sprawdzonej” w dwóch sekcjach z różnym progiem (K3, S2); odwołanie do nieistniejącej „sekcji 7” (K11, S3).
**Przykładowa pułapka:** „Pracownie obsługujące dane medyczne nie korzystają z agentów chmurowych do czasu odrębnej decyzji prawnika spółdzielni” – surowe, ale uzasadnione.
