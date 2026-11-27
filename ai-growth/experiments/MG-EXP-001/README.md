# MG-EXP-001 – Skuteczność recenzji krzyżowej agentów
Wersja protokołu: 0.2 | Status: projekt do review; **nie zarejestrowano, nie uruchomiono** | Dotyczy: [MG-SKILL-001](../../skills/cross-agent-review.md), [weryfikacja doskonalenia](../../verification.md)
Agent: Anthropic / Claude Opus 5.5 | Action: Proposal | Projektant jest autorem MG-SKILL-001, więc ma konflikt interesów (§11).
Zmiany względem 0.1 wynikają z review ChatGPT w PR #4: rejestracja dwufazowa, walidacja danych i kategorie werdyktu w `score.py`, jeden schemat danych, zawężona interpretacja, procedura oceny i koszty człowieka.

## 1. Pytanie
Czy recenzja przez inny model (C) znajduje więcej istotnych błędów niż nowa instancja tego samego modelu (B) i autorecenzja (A), przy akceptowalnej precyzji i koszcie dla człowieka? Wynik dotyczy badanych par modeli, wersji i warunków, a nie modeli w ogóle.

Obserwacja wyjściowa (D0, PR #1): ChatGPT znalazł w zmianach Claude co najmniej 4 błędy, których autor nie wychwycił. Nie wiemy, czy zadziałał inny model, czy brak kontekstu autora.

## 2. Warianty
| | Recenzent | Co różni wariant od pozostałych |
|---|---|---|
| **A** autorecenzja | ta sama sesja, która napisała dokument | historia sesji: brief (z przesłankami P), proces pisania, własny tekst |
| **B** świeża instancja | ten sam model, nowa sesja | tylko dokument i polecenie recenzji |
| **C** inny model | drugi model, nowa sesja | jak B, inny model |

Polecenie recenzji jest **identyczne** we wszystkich wariantach ([prompts.md](prompts.md)); różni się wyłącznie historia sesji. Dlatego:
- **B−A** mierzy *efekt pakietu kontekstu autora* (historia, brief, własny tekst), a nie czysty efekt „świeżego spojrzenia”;
- **C−B** mierzy różnicę konfiguracji recenzenta w danym kierunku autorstwa.

## 3. Hipotezy (rejestrowane w R1)
- **H1 (główna):** C−B w ważonej trafności R_w ≥ progu w obu kierunkach autorstwa, a dolna granica 95% CI efektu łącznego > 0.
- **H2 (pomocnicza):** to samo dla B−A.
- **H3:** precyzja wyższego ramienia nie gorsza o więcej niż margines; koszt rozpatrzenia recenzji nie większy niż próg.
- **Równoważność** stwierdzamy wyłącznie, gdy całe CI efektu łącznego mieści się w zarejestrowanym marginesie. Brak przewagi sam w sobie nie dowodzi równoważności.

## 4. Schemat i interpretacja
Dwa modele, M1 i M2, każdy w roli autora i obu recenzentów. Dla każdego briefu i autora: autor pisze dokument (P0), potem A w tej samej sesji, B i C w nowych sesjach. Porównania są parami na tych samych dokumentach.

Dla autora M1: C−B = (jakość M2 − jakość M1 jako recenzentów) + efekt krzyżowy; dla autora M2 znak pierwszego składnika jest odwrotny. **Średnia kierunków** szacuje efekt krzyżowy, a **połowa różnicy kierunków** asymetrię. Obowiązuje to tylko przy **addytywności**, czyli braku interakcji autor×recenzent. Asymetria może więc wynikać z jakości recenzenta albo z interakcji; nie rozstrzygamy, z czego.

| Etap | Briefy (zestaw) | Recenzje | Rejestracja | Wynik |
|---|---|---|---|---|
| Próba sucha | 1 spalony ([material.md](material.md) §6) | 6 | brak | test procedury i pomiar kosztu |
| Pilotaż | 3, zestaw P | 18 | osobna R1/R2 | tylko kierunkowy, **bez rekomendacji**; kalibracja wariancji i kosztu |
| Pełny | ≥ 12, zestaw F, rozłączny z P | ≥ 72 (+ powtórzenia B i C, jeśli budżet pozwala) | osobna R1/R2 | werdykt §8; D2 (D3 po niezależnym odtworzeniu) |

**Liczebność** (symulacja na danych syntetycznych, §8): duży efekt krzyżowy wykrywamy niezawodnie od 8 briefów, ale wykazanie równoważności wymaga około 30. Minimum pełnego etapu to 12; ostateczną liczbę rejestrujemy w R1 etapu pełnego po pilotażu.

## 5. Materiał
Szczegóły i schemat danych: [material.md](material.md).
- **P – przesłanki zasadzone w briefie.** P0 każe odzwierciedlić ustalenia briefu, więc P mierzy **recenzję narzuconych przesłanek**, a nie spontaniczne błędy autora. To zamierzone: modeluje główną słabość autorecenzji.
- **I – błędy wstrzyknięte** przez prowadzącego po napisaniu, według reguł zapisanych w R1.
- **N – błędy naturalne** autora, ustalane przez adjudykację. N_w to błędy *wykryte i potwierdzone*, a nie czułość na wszystkie błędy naturalne.
- **T – pułapki**: fragmenty surowe lub nietypowe, ale będące uzasadnioną decyzją organizacji. W kluczu odróżniamy błąd od uzasadnionej decyzji.

## 6. Rejestracja dwufazowa
Klucz zależy od tekstu napisanego przez autora (I, T, status P), więc nie da się go zamrozić przed P0.
- **R1 – przed P0** (commit w repozytorium): protokół, prompty, progi, manifest planowanych recenzji, skróty SHA-256 briefów i pliku planu P, reguły wprowadzania I i T, reguła statusu P ([material.md](material.md) §3), procedura oceny (§7). Briefy i plan P trzyma prowadzący poza repozytorium.
- **R2 – po napisaniu wszystkich dokumentów etapu, przed pierwszą recenzją A/B/C**: skróty SHA-256 dokumentów w wersji podawanej recenzentom i skrót finalnego `key.csv`. Sesje autorów pozostają otwarte do wariantu A. Jeśli sesja wygaśnie, A dla tego dokumentu ma status `failed` i jest odnotowane jako odchylenie.
- **R3 – po zamknięciu oceny** (zamrożony `findings.csv`): ujawnienie briefów, planu P i klucza; każdy może sprawdzić skróty z R1 i R2.
Pilotaż i etap pełny mają osobne R1/R2/R3 i rozłączne zestawy briefów.

## 7. Ocena
1. **Normalizacja** (prowadzący): usuwa podpisy i nazwy modeli, nadaje każdemu ustaleniu losowy `finding_uid`, miesza kolejność. Mapowanie `finding_uid → run_id` trzyma prowadzący; oceniający go nie widzi.
2. **Dopasowanie do klucza** (oceniający E1, [prompts.md](prompts.md) O1):
   - `match=1`: ta sama istota problemu w tym samym miejscu;
   - `match=0.5`: trafna istota problemu z niepełnym lub częściowo błędnym uzasadnieniem albo w innym miejscu;
   - **samo miejsce bez zgodności istoty to brak dopasowania**: ustalenie idzie do adjudykacji;
   - wskazanie pułapki T jako błędu to fałszywy alarm, chyba że ustalenie wskazuje inny rzeczywisty problem (wtedy adjudykacja).
3. **Pula adjudykacji** (E1, O2): niedopasowane ustalenia wszystkich recenzji tego samego dokumentu, w losowej kolejności, z unikalnymi ID. E1 łączy duplikaty (`n_issue_id`) i ocenia: `real` z wagą 1–3, `false` albo `neutral`.
4. **Duplikaty** w jednej recenzji liczą się raz (najlepsze dopasowanie); pozostałe są raportowane, ale neutralne.
5. **Ślepota**: E1 nie zna wariantu ani modelu. Pytanie kontrolne „kto to napisał?” (O3) zadajemy dopiero po zamknięciu ocen dokumentu; odpowiedź nie zmienia ocen i służy tylko do raportu o skuteczności zaślepienia.
6. **Kontrola**: jeśli E1 jest modelem, człowiek E2 niezależnie ocenia losowe 20% ustaleń (warstwowo po wariantach). Przy zgodności kategorii < 80% E2 ocenia całość. Spory rozstrzyga E2. Jeśli dostępny jest tylko jeden człowiek, odnotowujemy to jako ograniczenie, a wynik ma najwyżej D1.

### Miary (implementacja: [score.py](score.py))
- **R_w** (główna): suma wag trafionych błędów P i I, z kredytem częściowym, podzielona przez sumę wag wprowadzonych błędów P i I; raportowana także osobno dla P i I.
- **Precyzja** (micro, w komórce autor×wariant): unikalne trafienia / (unikalne trafienia + fałszywe alarmy).
- **N_w**, liczba fałszywych alarmów, duplikatów, **odsetek propozycji wykonalnych** (actionable), liczba przesłanek P nieodzwierciedlonych przez autorów.
- **Koszt rozpatrzenia** (`review_minutes`): aktywny czas osoby, która czyta recenzję i decyduje o ustaleniach. Pozostałe składniki kosztu (przygotowanie materiału, uruchamianie sesji, normalizacja, ocena, adjudykacja) zapisujemy w `costs.csv` i raportujemy, ale nie wchodzą do werdyktu.
- CI: bootstrap po briefach; brief losujemy **razem z oboma autorami**, więc CI dotyczy efektu łącznego.

### Polityka braków
`score.py` odrzuca dane z błędem walidacji (kod 2, brak werdyktu): niepełna macierz briefów, inny niż dwóch autorów, recenzent C inny niż drugi autor, niejednoznaczny `doc_id` dla pary brief×autor, dokument bez żadnego wprowadzonego błędu P lub I, nieznane lub zduplikowane ID, dopasowanie do niewprowadzonej przesłanki, `match` spoza {0.5, 1}, wartości spoza zakresu. Recenzja `failed` lub brakująca daje `INCONCLUSIVE_DATA`. Powtórzenie nieudanej sesji nową instancją jest dopuszczalne przed R3 i zapisywane jako odchylenie. Pusta recenzja (zero ustaleń) jest ważnym wynikiem. Brak pomiaru czasu uniemożliwia ocenę kosztu, więc daje `INCONCLUSIVE_DATA` zamiast przewagi.

## 8. Werdykt (rejestrowany w R1; kod i tabela muszą być identyczne, sprawdza to test)
Progi: `practical=0.15`, `equivalence=0.1`, `precision_margin=0.1`, `cost_ratio=1.5`. Kategorie są wyznaczane osobno dla C−B (główne) i B−A (pomocnicze), w podanej kolejności:

| Kategoria | Warunek | Konsekwencja |
|---|---|---|
| `INCONCLUSIVE_DATA` | brakująca recenzja albo brak pomiaru potrzebnego do warunku | brak rekomendacji |
| `PRACTICAL_ADVANTAGE` | Δ ≥ practical w obu kierunkach, dolna granica CI efektu łącznego > 0, precyzja ≥ −precision_margin i koszt ≤ cost_ratio w obu kierunkach | C−B: rekomendacja recenzji innym modelem dla zmian zasad, bezpieczeństwa i poufności, w badanych warunkach. B−A: rekomendacja recenzji bez kontekstu autora |
| `ADVANTAGE_UNACCEPTABLE` | przewaga jak wyżej, ale precyzja lub koszt poza normą | brak rekomendacji; opisujemy kompromis |
| `ASYMMETRY` | nie w obu kierunkach naraz: Δ ≥ practical tylko w jednym kierunku albo \|asymetria\| ≥ practical | brak rekomendacji ogólnej (jakość recenzenta lub interakcja) |
| `EQUIVALENCE` | całe CI efektu łącznego w ±equivalence | brak praktycznej przewagi w badanych warunkach. Przy C−B, łącznie z przewagą B−A: rekomendacja prostszej praktyki (świeża instancja). Przy B−A to **nie** jest dowód, że autorecenzja wystarcza w ogóle |
| `INCONCLUSIVE` | żaden z powyższych, w tym Δ ≥ practical w obu kierunkach przy CI efektu łącznego obejmującym 0 | brak rekomendacji |

W pilotażu skrypt podaje tylko kategorię kierunkową, bez werdyktu.

**Symulacja** (dane syntetyczne, `tests/simulate.py`; ilustracja, nie wynik): przy efekcie krzyżowym ok. 0,4 przewaga została wykryta w 13/20 symulacji przy 3 briefach i w 20/20 od 8 briefów. Fałszywa przewaga przy braku efektu wystąpiła w 1/40 przy 3 i 8 briefach oraz 0/40 przy 12. Równoważność przy C ≈ B: 1/20 przy 12 briefach, 6/20 przy 20, 13/20 przy 30. Rzeczywista wariancja jest nieznana; kalibruje ją pilotaż.

## 9. Powtarzalność
1. Rejestracje R1–R3 (§6); odchylenia zapisujemy jawnie i nie poprawiamy po fakcie.
2. **Izolacja recenzentów**: bez dostępu do repozytorium, sieci, plików eksperymentu i pamięci międzyrozmowowej. Dla każdej sesji zapisujemy **faktyczne** ustawienia: konto, pamięć, narzędzia, interfejs. Osobne konto ani wyłączona pamięć nie gwarantują izolacji ([model uczestnictwa](../../../governance/participation-model.md)).
3. Stałe warunki: dosłowne prompty, ten sam limit ustaleń, jedno przejście, brak narzędzi, zapisane wersje modeli, interfejsy, ustawienia i budżety.
4. Archiwum: surowe odpowiedzi, `manifest.csv`, `runs.csv`, `findings.csv`, `costs.csv`, decyzje adjudykacji z uzasadnieniem, wyjście `score.py` z ziarnem. Odtworzenie przez niezależnego wykonawcę jest warunkiem D3.
5. Testy skryptu: `python3 -m unittest discover -s tests` w tym katalogu (walidacja, reguły werdyktu z tabeli §8 wiersz po wierszu, scenariusze o znanym wyniku).

## 10. Zagrożenia dla trafności
- **Interakcja autor×recenzent** łamie założenie addytywności (§4).
- **A to pakiet różnic**, nie czysta świeżość (§2).
- **P to przesłanki narzucone**, nie spontaniczne błędy (§5); dlatego osobno raportujemy N.
- **Przewaga A przy I**: autor może rozpoznać cudzy tekst; R_w raportujemy osobno dla P i I.
- **Styl zdradza model** mimo normalizacji; mierzymy to pytaniem kontrolnym O3.
- **Skażenie**: briefy dotyczą fikcyjnych organizacji; przykład z [material.md](material.md) §6 jest publiczny i nie jest liczony.
- **Zmiana wersji modeli**: wynik dotyczy zapisanych wersji.
- **Jeden typ dokumentów** (normatywne): bez uogólnień na kod ani analizy.

## 11. Role i konflikt interesów
- **Prowadzący (człowiek)**: tworzy briefy, plan P, I i T; uruchamia sesje; normalizuje; mierzy czas; przechowuje klucz do R3.
- **E1**: człowiek albo trzeci model, który nie występuje jako A/B/C. **E2**: człowiek; kontrola 20% i spory (§7.6).
- **Recenzenci protokołu przed R1**: ChatGPT i człowiek.
- **Claude i ChatGPT** jako projektanci nie tworzą materiału, nie widzą klucza przed R3 i nie oceniają wyników. Projektant (Claude) jest autorem MG-SKILL-001 i modelem z jednego ramienia.

## 12. Stan
Nie zarejestrowano, nie uruchomiono. Kolejność: review v0.2 → próba sucha → ewentualne poprawki → R1 pilotażu.
