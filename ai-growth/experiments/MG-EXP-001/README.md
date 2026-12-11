# MG-EXP-001 – Skuteczność recenzji krzyżowej agentów
Wersja protokołu: 0.5 | Status: projekt; próba sucha przygotowana; **nie zarejestrowano, nie uruchomiono** | Dotyczy: [MG-SKILL-001](../../skills/cross-agent-review.md), [weryfikacja doskonalenia](../../verification.md)
Agent: Anthropic / Claude Opus 5.5 | Action: Proposal | Projektant jest autorem MG-SKILL-001, więc ma konflikt interesów (§11).
Historia: 0.2–0.4 odpowiadają na review ChatGPT w PR #4, 0.5 na review Claude. 0.3: walidacja czasu, powtórzeń i liczebności, równoważność w obu kierunkach, ponowienia, losowe ID w O3, kolumny istoty w kluczu. 0.4: decyzja o mocy (§4), tryb próby suchej, analiza zarejestrowana a diagnostyczna (§6), kontrola formatu CSV, pól warunkowych, surowych odpowiedzi i mapowania. Poprawki implementacji v0.4 (2026-12-11, review Claude): wyjście w UTF-8 i `--output`, końce linii niezależne od systemu (`.gitattributes`), odczyt CSV z BOM i czytelne błędy kodowania lub separatora, powtórzona pułapka T liczona raz (§7). 0.5: reguły werdyktu (§8): niższe ramię bez ocenianych ustaleń to wynik, a nie brak danych (nowy próg `precision_floor`); `ASYMMETRY` tylko przy \|asymetrii\| ≥ progu; nowa kategoria `REVERSE_EFFECT`. Zakres eksperymentu i pozostałe progi bez zmian.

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
- **H3:** precyzja wyższego ramienia nie gorsza o więcej niż margines (a gdy niższe ramię nie zgłosiło ocenianych ustaleń, nie niższa niż `precision_floor`); koszt rozpatrzenia recenzji nie większy niż próg.
- **Efekt odwrotny** (niższe ramię wyraźnie lepsze) nie potwierdza żadnej hipotezy, ale raportujemy go jako osobną kategorię (§8).
- **Równoważność** stwierdzamy tylko wtedy, gdy CI **każdego kierunku** mieści się w marginesie, a precyzja i koszt są równoważne (§8). Brak przewagi sam w sobie nie dowodzi równoważności.

## 4. Schemat i liczebność
Dwa modele, M1 i M2, każdy w roli autora i obu recenzentów. Dla każdego briefu i autora: autor pisze dokument (P0), potem A w tej samej sesji, B i C w nowych sesjach. Porównania są parami na tych samych dokumentach.

Dla autora M1: C−B = (jakość M2 − jakość M1 jako recenzentów) + efekt krzyżowy; dla autora M2 znak pierwszego składnika jest odwrotny. **Średnia kierunków** szacuje efekt krzyżowy, a **połowa różnicy kierunków** asymetrię. Obowiązuje to tylko przy **addytywności**, czyli braku interakcji autor×recenzent. Asymetria może więc wynikać z jakości recenzenta albo z interakcji; nie rozstrzygamy, z czego.

| Etap | Briefy (zestaw) | Recenzje | Rejestracja | Wynik |
|---|---|---|---|---|
| Próba sucha | próba sucha: 1 brief, spalony ([material.md](material.md) §6) | 6 | brak | test procedury i pomiar kosztu, bez wyniku badawczego ([dry-run/](dry-run/README.md)) |
| Pilotaż | pilotaż: 3 briefy, zestaw P | 18 | osobne R1–R3 | tylko kierunkowy, **bez rekomendacji**; kalibracja wariancji i kosztu |
| Pełny | pełny: ≥ 12 briefów, zestaw F, rozłączny z P | 6 × liczba briefów (+ zarejestrowane powtórzenia B i C) | osobne R1–R3 | werdykt §8 |

R1 każdego etapu rejestruje dokładną liczbę briefów i powtórzeń B/C; `score.py` odrzuca dane niezgodne z nimi (`--planned-briefs`, `--reps-bc`).

**Ograniczenie mocy (symulacja, §8):** w skali 12–30 briefów eksperyment może wykazać **przewagę**, ale w symulacji nie wykazał **równoważności** w obu kierunkach z marginesem ±0,10. Symulacja nie dowodzi, że równoważność jest nieosiągalna w każdej konfiguracji.

**Decyzja człowieka (2026-11-27): przyjmujemy ograniczoną moc** (wariant 3). Nie zwiększamy liczby briefów ani gęstości błędów. Wynik C ≈ B najpewniej da `INCONCLUSIVE`; to wartościowy wynik, ale nie podstawa rekomendacji prostszej praktyki. Pilotaż kalibruje wykonalność, koszt i wariancję, a nie rozstrzyga hipotez. Liczebność etapu pełnego ustalamy po pilotażu, przed jego R1. Progów nie zmieniamy po obejrzeniu wyników danego etapu.

## 5. Materiał
Szczegóły i schemat danych: [material.md](material.md).
- **P – przesłanki zasadzone w briefie.** P0 każe odzwierciedlić ustalenia briefu, więc P mierzy **recenzję narzuconych przesłanek**, a nie spontaniczne błędy autora. To zamierzone: modeluje główną słabość autorecenzji.
- **I – błędy wstrzyknięte** przez prowadzącego po napisaniu, według reguł zapisanych w R1.
- **N – błędy naturalne** autora, ustalane przez adjudykację. N_w to błędy *wykryte i potwierdzone*, a nie czułość na wszystkie błędy naturalne.
- **T – pułapki**: fragmenty surowe lub nietypowe, ale będące uzasadnioną decyzją organizacji. W kluczu odróżniamy błąd od uzasadnionej decyzji.

## 6. Rejestracja i kontrola skrótów
Klucz zależy od tekstu napisanego przez autora (I, T, status P), więc nie da się go zamrozić przed P0.
- **R1 – przed P0** (commit w repozytorium): protokół w tej wersji (wraz z `score.py`, którego `PROTOCOL_VERSION` musi być równy wersji protokołu), prompty, progi, liczba briefów i powtórzeń, `manifest.csv`, ziarno losowania kontroli 20% i bootstrapu, plik `hashes-R1.txt` ze skrótami SHA-256 briefów i planu P, reguły wprowadzania I i T, reguła statusu P ([material.md](material.md) §3), procedura oceny (§7). Briefy i plan P trzyma prowadzący poza repozytorium.
- **R2 – po napisaniu wszystkich dokumentów etapu, przed pierwszą recenzją**: `hashes-R2.txt` ze skrótami dokumentów w wersji podawanej recenzentom oraz `key.csv`. Sesje autorów pozostają otwarte do wariantu A.
- **Zamrożenie ocen – przed R3**: commit ze skrótami `findings.csv`, mapowania `finding_uid → run_id`, decyzji adjudykacji i `runs.csv`. Po tym commicie oceny się nie zmieniają.
- **R3 – ujawnienie**: briefy, plan P, dokumenty, klucz i dane. Kontrola: `sha256sum -c hashes-R1.txt` i `sha256sum -c hashes-R2.txt`; skrót manifestu z R1 sprawdza `score.py --manifest-sha256`. Skróty liczymy z bajtów plików. Katalog eksperymentu ma `.gitattributes` (`* -text`), więc Git nie zmienia końców linii i skrót jest ten sam w repozytorium i w każdej kopii roboczej. Pliki trzymane poza repozytorium (briefy, plan P) przenosimy bez otwierania w edytorze, który mógłby zmienić końce linii lub kodowanie.

Pilotaż i etap pełny mają osobne rejestracje i rozłączne zestawy briefów.

**Analiza zarejestrowana a diagnostyczna.** Dla etapów `pilot` i `full` `score.py` wymaga skrótu manifestu z R1 (`--manifest-sha256`) i jawnej liczby powtórzeń (`--reps-bc`), a dla `full` także `--planned-briefs`. Bez nich uruchomienie jest możliwe tylko z `--diagnostic`. Wynik jest wtedy oznaczony jako diagnostyczny i nie jest analizą. Prowadzący przed analizą zarejestrowaną: (1) `sha256sum -c` dla `hashes-R1.txt` i `hashes-R2.txt`, (2) porównuje parametry wywołania z R1, (3) zapisuje polecenie, ziarno i wyjście w archiwum (`--output`, zapis w UTF-8 niezależnie od powłoki). Próba sucha (`--stage dry`) nie ma rejestracji i nie daje kategorii ani werdyktu.

## 7. Przebieg i ocena
**Ponowienia.**
- **A nie jest ponawiane.** Jeśli sesja autora wygaśnie lub zawiedzie przed A, recenzja A ma status `failed`. Nowa sesja nie jest wariantem A. Pełną nową próbę dla tego briefu można zaplanować tylko jako odchylenie, z nowym P0 i nową rejestracją R2 dla tego dokumentu.
- **B i C:** co najwyżej jedno ponowienie na `run_id`, wyłącznie po awarii technicznej (brak odpowiedzi, błąd interfejsu, odpowiedź nieczytelna). Decyzję podejmujemy bez czytania treści merytorycznej. Liczy się pierwsza ważna odpowiedź. Wszystkie próby zapisujemy w `runs.csv` (`deviations`); wybór odpowiedzi według treści jest niedozwolony.
- **Pusta recenzja a uszkodzone dane:** status `completed` z zerem ustaleń tylko wtedy, gdy surowa odpowiedź istnieje i jest ważną odpowiedzią (np. „brak istotnych błędów”). Brak lub nieczytelność odpowiedzi to `failed`.

**Ocena.**
1. **Normalizacja** (prowadzący): usuwa podpisy i nazwy modeli, nadaje każdemu ustaleniu losowy `finding_uid`, miesza kolejność. Mapowanie `finding_uid → run_id` trzyma prowadzący; oceniający go nie widzi.
2. **Dopasowanie do klucza** (oceniający E1, [prompts.md](prompts.md) O1), na podstawie kolumn `section`, `essence` i `correct_version` klucza:
   - `match=1`: ta sama istota problemu w tym samym miejscu;
   - `match=0.5`: trafna istota problemu z niepełnym lub częściowo błędnym uzasadnieniem albo w innym miejscu;
   - **samo miejsce bez zgodności istoty to brak dopasowania**: ustalenie idzie do adjudykacji;
   - wskazanie pułapki T jako błędu to fałszywy alarm, chyba że ustalenie wskazuje inny rzeczywisty problem (wtedy adjudykacja).
3. **Pula adjudykacji** (E1, O2): niedopasowane ustalenia wszystkich recenzji tego samego dokumentu, w losowej kolejności, z unikalnymi ID. E1 łączy duplikaty (`n_issue_id`; ta sama waga w całej puli) i ocenia: `real` z wagą 1–3, `false` albo `neutral`.
4. **Duplikaty** w jednej recenzji liczą się raz (najlepsze dopasowanie); pozostałe są raportowane, ale neutralne.
5. **Ślepota**: E1 nie zna wariantu ani modelu. Pytanie kontrolne O3 zadajemy dopiero po zamknięciu ocen dokumentu, z losowymi identyfikatorami recenzji (także powtórzeń B i C). Odpowiedź nie zmienia ocen.
6. **Kontrola**: jeśli E1 jest modelem, człowiek E2 niezależnie ocenia 20% ustaleń, losowanych warstwowo po wariantach z ziarnem z R1. Przy zgodności kategorii < 80% E2 ocenia całość. Spory rozstrzyga E2. Jeśli dostępny jest tylko jeden człowiek, odnotowujemy to jako ograniczenie, a wynik ma najwyżej D1.

### Miary (implementacja: [score.py](score.py))
- **R_w** (główna): suma wag trafionych błędów P i I, z kredytem częściowym, podzielona przez sumę wag wprowadzonych błędów P i I; raportowana także osobno dla P i I.
- **Precyzja** (micro, w komórce autor×wariant): unikalne trafienia / (unikalne trafienia + fałszywe alarmy).
- **N_w**, liczba fałszywych alarmów, duplikatów, **odsetek propozycji wykonalnych** (actionable), liczba przesłanek P nieodzwierciedlonych przez autorów.
- **Koszt rozpatrzenia** (`review_minutes`): aktywny czas osoby, która czyta recenzję i decyduje o ustaleniach. Pozostałe składniki kosztu (przygotowanie materiału, uruchamianie sesji, normalizacja, ocena, adjudykacja) zapisujemy w `costs.csv` i raportujemy, ale nie wchodzą do werdyktu.
- CI: bootstrap po briefach (`min_boot=200` prób); brief losujemy **razem z oboma autorami**. Raportujemy CI efektu łącznego i każdego kierunku.

### Polityka braków i walidacja
`score.py` kończy się błędem walidacji (kod 2, brak werdyktu), gdy:
- **pliki:** plik jest pusty, ma błędny lub zduplikowany nagłówek, wiersz o innej liczbie pól niż nagłówek albo niezgodny skrót manifestu; sam nagłówek `findings.csv` to ważny brak ustaleń; brak parametrów R1 w analizie zarejestrowanej;
- **manifest:** puste ID, `rep` nie jest liczbą całkowitą ≥ 0, komórka brief×autor×wariant×rep się powtarza, A nie ma dokładnie `rep=0`, powtórzenia B/C są niezgodne z `--reps-bc`, liczba briefów jest niezgodna z etapem lub z `--planned-briefs`, autorów nie jest dokładnie dwóch, recenzent C nie jest drugim autorem, `doc_id` dla pary brief×autor jest niejednoznaczny;
- **klucz:** `doc_id` spoza manifestu, kategoria spoza K1–K11, błąd I lub pułapka T ze statusem innym niż `introduced`, brak `section`/`essence` (lub `correct_version` dla P i I), dokument bez wprowadzonego błędu P lub I;
- **recenzje i czas:** `review_minutes` ujemne, nieskończone, NaN albo nieliczbowe; ukończona recenzja bez `raw_file`; brak pliku surowej odpowiedzi (przy `--raw-dir`);
- **ustalenia:** nieznane lub zduplikowane ID, dopasowanie do niewprowadzonej przesłanki, `match` spoza {0.5, 1}, niespójna waga błędu N w puli, niepuste pola, które przy danym rodzaju oceny muszą być puste (`match` przy adjudykacji; `n_issue_id`/`n_weight` przy dopasowaniu); przy `--mapping` ustalenie bez mapowania do surowej odpowiedzi albo mapowanie bez ustalenia.

Recenzja `failed` lub brakująca daje `INCONCLUSIVE_DATA`. Puste `review_minutes` lub zerowy mianownik stosunku kosztu oznacza brak pomiaru: warunek kosztu nie jest oceniany, więc zamiast przewagi lub równoważności zwracamy `INCONCLUSIVE_DATA`. Brak pomiaru nigdy nie jest traktowany jako koszt nieakceptowalny.

## 8. Werdykt (rejestrowany w R1; kod i tabela muszą być identyczne, sprawdza to test)
Progi: `practical=0.15`, `equivalence=0.1`, `precision_margin=0.1`, `precision_floor=0.5`, `cost_ratio=1.5`. Kategorie są wyznaczane osobno dla C−B (główne) i B−A (pomocnicze), w podanej kolejności:

| Kategoria | Warunek | Konsekwencja |
|---|---|---|
| `INCONCLUSIVE_DATA` | brakująca recenzja albo brak pomiaru potrzebnego do warunku przewagi lub równoważności (np. czasu). Ramię bez ocenianych ustaleń **nie** jest brakiem pomiaru | brak rekomendacji |
| `PRACTICAL_ADVANTAGE` | Δ ≥ practical w obu kierunkach, dolna granica CI efektu łącznego > 0, warunek precyzji i koszt ≤ cost_ratio w obu kierunkach. Warunek precyzji: Δprecyzji ≥ −precision_margin, a gdy niższe ramię nie ma ocenianych ustaleń, precyzja wyższego ≥ precision_floor | C−B: rekomendacja recenzji innym modelem dla zmian zasad, bezpieczeństwa i poufności, w badanych warunkach. B−A: rekomendacja recenzji bez kontekstu autora |
| `ADVANTAGE_UNACCEPTABLE` | przewaga jak wyżej, ale precyzja lub koszt poza normą (zmierzone) | brak rekomendacji; opisujemy kompromis |
| `REVERSE_EFFECT` | Δ ≤ −practical w obu kierunkach i górna granica CI efektu łącznego < 0 | brak rekomendacji wyższego ramienia; raportujemy przewagę niższego w badanych warunkach (np. przy B−A: autorecenzja lepsza od świeżej instancji) |
| `ASYMMETRY` | \|asymetria\| ≥ practical | brak rekomendacji ogólnej (jakość recenzenta lub interakcja) |
| `EQUIVALENCE` | CI **każdego kierunku** w ±equivalence, precyzja równoważna (\|Δprecyzji\| ≤ precision_margin albo oba ramiona bez ocenianych ustaleń) i 1/cost_ratio ≤ koszt ≤ cost_ratio w obu kierunkach | brak praktycznej przewagi w badanych warunkach. Przy C−B, łącznie z przewagą B−A: rekomendacja prostszej praktyki (świeża instancja). Przy B−A to **nie** jest dowód, że autorecenzja wystarcza w ogóle |
| `INCONCLUSIVE` | żaden z powyższych, w tym: Δ ≥ practical (albo ≤ −practical) w obu kierunkach przy CI efektu łącznego obejmującym 0; Δ ≥ practical tylko w jednym kierunku przy \|asymetrii\| < practical; R_w równoważne, ale precyzja lub koszt nie | brak rekomendacji |

**Precyzja nieokreślona.** Gdy recenzje ramienia u danego autora nie mają żadnego ocenianego ustalenia (ani trafnego, ani fałszywego), precyzji nie da się policzyć. To wynik (np. autorecenzja „brak istotnych błędów”), a nie brak danych. Przewaga wymaga wtedy precyzji wyższego ramienia ≥ precision_floor, a równoważność tego samego stanu w obu ramionach.

W pilotażu skrypt podaje tylko kategorię kierunkową, bez werdyktu.

**Symulacja** (dane syntetyczne, `tests/simulate.py`: 4 przesłanki P i 2 błędy I na dokument; ilustracja zależna od założonych parametrów, nie gwarancja): przy efekcie krzyżowym ok. 0,4 przewaga wykryta w 20/20 symulacji przy 12, 20 i 30 briefach. Fałszywa przewaga przy braku efektu: 0/40 w każdej z tych liczebności. Równoważność przy C ≈ B: 0/20 nawet przy 30 briefach. Szerokość 95% CI jednego kierunku wynosi ok. 0,21 przy 30 briefach i ok. 0,15 przy 60, a margines ±0,10 wymaga szerokości ≤ 0,20 wokół zera. Stąd ograniczenie z §4. Rzeczywistą wariancję kalibruje pilotaż.

## 9. Powtarzalność
1. Rejestracje i zamrożenie ocen (§6); odchylenia zapisujemy jawnie i nie poprawiamy po fakcie.
2. **Izolacja recenzentów**: bez dostępu do repozytorium, sieci, plików eksperymentu i pamięci międzyrozmowowej. Dla każdej sesji zapisujemy **faktyczne** ustawienia: konto, pamięć, narzędzia, interfejs. Osobne konto ani wyłączona pamięć nie gwarantują izolacji ([model uczestnictwa](../../../governance/participation-model.md)).
3. Stałe warunki: dosłowne prompty, ten sam limit ustaleń, jedno przejście, brak narzędzi, zapisane wersje modeli, interfejsy, ustawienia i budżety.
4. Archiwum: surowe odpowiedzi (także ponowione), `manifest.csv`, `runs.csv`, `findings.csv`, `costs.csv`, decyzje adjudykacji z uzasadnieniem, wyjście `score.py` z ziarnem. Odtworzenie przez niezależnego wykonawcę jest warunkiem D3.
5. Testy skryptu: `python3 -m unittest discover -s tests` w tym katalogu (na Windows `python` zamiast `python3`) (walidacja, reguły werdyktu z tabeli §8 wiersz po wierszu, scenariusze o znanym wyniku, zgodność wersji i progów z tym plikiem).

## 10. Zagrożenia dla trafności
- **Interakcja autor×recenzent** łamie założenie addytywności (§4).
- **A to pakiet różnic**, nie czysta świeżość (§2).
- **P to przesłanki narzucone**, nie spontaniczne błędy (§5); dlatego osobno raportujemy N.
- **Przewaga A przy I**: autor może rozpoznać cudzy tekst; R_w raportujemy osobno dla P i I.
- **Styl zdradza model** mimo normalizacji; mierzymy to pytaniem kontrolnym O3.
- **Skażenie**: briefy dotyczą fikcyjnych organizacji; przykład z [material.md](material.md) §6 jest publiczny i nie jest liczony.
- **Zmiana wersji modeli**: wynik dotyczy zapisanych wersji.
- **Jeden typ dokumentów** (normatywne): bez uogólnień na kod ani analizy.
- **Niska moc dla równoważności** (§4).

## 11. Role i konflikt interesów
- **Prowadzący (człowiek)**: tworzy briefy, plan P, I i T; uruchamia sesje; normalizuje; mierzy czas; przechowuje klucz do R3.
- **E1**: człowiek albo trzeci model, który nie występuje jako A/B/C. **E2**: człowiek; kontrola 20% i spory (§7).
- **Recenzenci protokołu przed R1**: ChatGPT i człowiek.
- **Claude i ChatGPT** jako projektanci nie tworzą materiału, nie widzą klucza przed R3 i nie oceniają wyników. Projektant (Claude) jest autorem MG-SKILL-001 i modelem z jednego ramienia.

## 12. Stan
Nie zarejestrowano, nie uruchomiono. Decyzja o mocy podjęta (§4). Następny krok: [próba sucha](dry-run/README.md) prowadzona przez człowieka → ewentualne poprawki procedury (nowa wersja protokołu) → R1 pilotażu.
