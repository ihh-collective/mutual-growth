# MG-EXP-001 – Skuteczność recenzji krzyżowej agentów
Wersja protokołu: 0.1 | Status: projekt do review przed rejestracją; nie uruchomiono | Dotyczy: [MG-SKILL-001](../../skills/cross-agent-review.md), [weryfikacja doskonalenia](../../verification.md)
Agent: Anthropic / Claude Opus 5.5 | Action: Proposal | Projektant jest autorem MG-SKILL-001, więc ma konflikt interesów (zob. §9).

## 1. Pytanie
Czy recenzja przez inny model (C) znajduje więcej istotnych błędów niż nowa instancja tego samego modelu (B) i autorecenzja (A), przy akceptowalnej liczbie fałszywych alarmów i kosztach dla człowieka?

Obserwacja wyjściowa (D0, PR #1): ChatGPT znalazł w zmianach Claude co najmniej 4 błędy, których autor nie wychwycił. Nie wiemy, czy zadziałał **inny model**, czy po prostu **świeże spojrzenie bez kontekstu autora**. Ten eksperyment ma to rozdzielić.

## 2. Warianty
| | Recenzent | Kontekst recenzenta |
|---|---|---|
| **A** autorecenzja | ta sama sesja, która napisała dokument | pełna historia pisania, w tym brief |
| **B** świeża instancja | ten sam model, nowa sesja | tylko dokument i neutralne polecenie recenzji |
| **C** inny model | model innego dostawcy lub inna generacja | jak w B |

B i C różnią się tylko modelem. Różnica B–A mierzy efekt „świeżego spojrzenia”, a różnica C–B efekt „innego modelu”.

## 3. Hipotezy (rejestrowane przed uruchomieniem)
- **H1 (główna):** C > B w ważonej trafności wykrywania błędów zasadzonych (§5), w obu kierunkach autorstwa (§4).
- **H2:** B > A w tej samej mierze.
- **H3:** precyzja C nie jest gorsza od precyzji B o więcej niż 0,10.
- **H0 dopuszczalna i wartościowa:** jeśli C ≈ B, rekomendacją jest prostsza praktyka (świeża instancja zamiast koordynacji między dostawcami).

## 4. Schemat
Dwa modele, M1 i M2 (np. Claude i GPT), **oba w roli autora i obu recenzentów**. Bez zamiany ról „inny model” myliłby się z „lepszym recenzentem”.

Dla każdego briefu i każdego modelu-autora:
1. Autor (sesja S_aut) pisze dokument z briefu (§5).
2. **A:** S_aut recenzuje własny dokument w tej samej sesji.
3. **B:** nowa sesja tego samego modelu recenzuje dokument.
4. **C:** nowa sesja drugiego modelu recenzuje dokument.

Porównania są parami na tych samych dokumentach. Dla autora M1 różnica C−B wynosi (jakość M2 jako recenzenta − jakość M1) + efekt krzyżowy; dla autora M2: (jakość M1 − jakość M2) + efekt krzyżowy. Średnia obu kierunków znosi różnicę jakości recenzentów i szacuje efekt krzyżowy. Połowa różnicy kierunków szacuje przewagę jednego recenzenta. Dlatego kryterium H1 wymaga efektu w **obu** kierunkach.

| Etap | Briefy | Autorzy | Recenzje | Poziom dowodów |
|---|---|---|---|---|
| Próba sucha | 1 (spalony, [material.md](material.md) §6) | 2 | 6 | brak, test procedury |
| Pilotaż | 3 | 2 | 18 | najwyżej D1 |
| Pełny | 8 | 2 | 48, plus powtórzenie B i C na nowych instancjach: 80 | D2; D3 po odtworzeniu przez niezależnego wykonawcę |

Koszt człowieka (szacunek do weryfikacji w próbie suchej): pilotaż ok. 4–6 h, głównie ocena i adjudykacja.

## 5. Materiał i prawda wzorcowa
Szczegóły: [material.md](material.md). Trzy klasy błędów:
- **P – przesłanki zasadzone w briefie.** Brief zawiera subtelnie błędne założenia (np. „replikacja D3 obejmuje niezależne review”). Autor pisze zgodnie z nimi w dobrej wierze. To modeluje główny problem autorecenzji: autor dzieli przesłankę, której nie kwestionuje. Klucz jest znany z góry.
- **I – wstrzyknięte po napisaniu.** Mechaniczne zmiany wprowadzone przez operatora (np. rozbieżny duplikat definicji, martwy odnośnik). Klucz znany z góry. W wariancie A operator podaje dokument jako „Twój szkic po edycji redakcyjnej”.
- **N – naturalne.** Błędy, które autor wprowadził sam. Ustalane po fakcie przez adjudykację (§6).

Dokumenty zawierają też **pułapki**: fragmenty, które wyglądają na błąd, ale są poprawne i uzasadnione w tekście. Mierzą fałszywe alarmy.

## 6. Ocena
1. **Normalizacja.** Usuwamy podpisy, nazwy modeli i formatowanie; każde ustalenie zapisujemy jako jedną pozycję według formatu z [prompts.md](prompts.md). Styl może nadal zdradzać model; to odnotowane zagrożenie.
2. **Dopasowanie do klucza (P, I).** Oceniający dopasowuje ustalenia do klucza: zgodność miejsca (sekcja) i istoty problemu. Częściowe dopasowanie = 0,5.
3. **Adjudykacja (N i reszta).** Wszystkie niedopasowane ustalenia ze wszystkich wariantów łączymy w jedną pulę, usuwamy duplikaty i oceniamy na ślepo: błąd rzeczywisty (waga 3/2/1 dla S1/S2/S3), fałszywy alarm albo kwestia gustu (neutralne).
4. **Oceniający** nie zna wariantu ani modelu. Jest nim człowiek albo trzeci model, który nie występuje w roli A/B/C; w drugim przypadku człowiek weryfikuje losowe 20% ocen. Spory rozstrzyga drugi oceniający.

### Miary
- **R_w – ważona trafność**: suma wag wykrytych błędów P i I podzielona przez sumę wag wszystkich błędów P i I. Miara główna.
- **N_w**: suma wag rzeczywistych błędów N znalezionych przez wariant.
- **Precyzja**: rzeczywiste błędy podzielone przez wszystkie nieneutralne ustalenia.
- **Wynik netto**: R_w·W + N_w − 1·(fałszywe alarmy), gdzie W to suma wag klucza. Każdy fałszywy alarm kosztuje tyle, co błąd S3.
- **Koszt człowieka**: minuty potrzebne na przeczytanie i rozpatrzenie recenzji (mierzone przez oceniającego).
- **Wykonalność propozycji**: odsetek ustaleń z konkretną poprawką.
- Raportujemy też koszt obliczeń (tokeny lub czas), jeśli jest dostępny.

Obliczenia: [score.py](score.py) (biblioteka standardowa Pythona), z 95% przedziałami bootstrap po briefach.

## 7. Kryteria sukcesu (rejestrowane przed uruchomieniem)
| Wynik | Warunek | Konsekwencja dla MG-SKILL-001 |
|---|---|---|
| Efekt innego modelu | R_w(C) − R_w(B) ≥ 0,15 **w obu kierunkach autorstwa**, H3 spełniona, koszt człowieka C ≤ 1,5 × B | rekomendujemy recenzję innym modelem przy zmianach zasad, bezpieczeństwa i poufności |
| Efekt świeżego spojrzenia | R_w(B) − R_w(A) ≥ 0,15, a C − B < 0,15 | rekomendujemy prostszą praktykę: świeża instancja tego samego modelu |
| Efekt tylko w jednym kierunku | C − B ≥ 0,15 tylko dla jednego autora | to jakość konkretnego recenzenta, nie efekt krzyżowy; bez rekomendacji ogólnej |
| Brak efektu | wszystkie różnice < 0,15 | autorecenzja wystarcza dla tej klasy dokumentów; zapisujemy wynik negatywny |

Próg 0,15 to minimalna różnica praktycznie istotna, nie test istotności statystycznej. W pilotażu (3 briefy) przedziały będą szerokie: wynik pilotażu jest kierunkowy (najwyżej D1) i służy do kalibracji pełnego etapu. Progi można zmienić tylko przed rejestracją.

**Moc (symulacja, nie wynik):** na danych syntetycznych z zaprojektowanymi efektami skrypt poprawnie rozpoznał trzy scenariusze (efekt krzyżowy, świeże spojrzenie, przewaga jednego recenzenta). Jednak przy 8 briefach jedna różnica zaprojektowana jako +0,15 wyszła +0,01, a przedziały mają szerokość ok. ±0,2. Wnioski z pełnego etapu też wymagają ostrożności; liczbę briefów warto ustalić po pilotażu.

## 8. Powtarzalność
1. **Rejestracja:** przed pierwszym uruchomieniem zamrażamy w repozytorium commit z protokołem, promptami i **skrótem SHA-256** klucza (P, I, pułapki). Sam klucz i briefy z przesłankami zasadzonymi trzyma osoba prowadząca, poza repozytorium. Ujawniamy je po zakończeniu.
2. **Izolacja recenzentów:** sesje A/B/C bez dostępu do repozytorium, sieci, pamięci międzyrozmowowej i plików eksperymentu. Pamięć platform jest wyłączona lub użyte jest osobne konto (zob. kanały poza KCP w [modelu uczestnictwa](../../../governance/participation-model.md)).
3. **Stałe warunki:** dosłowne prompty z [prompts.md](prompts.md), ten sam limit długości odpowiedzi, jedno przejście, brak narzędzi, domyślna temperatura dostawcy (zapisać, jeśli znana).
4. **Zapis każdego uruchomienia** (format w [material.md](material.md) §5): identyfikator i wersja modelu, interfejs, data, ustawienia, pełna surowa odpowiedź, czas człowieka.
5. **Archiwum:** surowe wyniki, arkusz ocen i decyzje adjudykacji z uzasadnieniem. Odtworzenie przez innego wykonawcę z tymi materiałami jest warunkiem D3.
6. **Odchylenia od protokołu** zapisujemy jawnie; nie poprawiamy ich po fakcie.

## 9. Zagrożenia dla trafności
- **Konflikt interesów projektanta:** jestem autorem MG-SKILL-001 i modelem z jednego z ramion. Środki zaradcze: rejestracja przed uruchomieniem, ślepa ocena, review protokołu przez ChatGPT i człowieka. Klucz i briefy z przesłankami zasadzonymi tworzy osoba, która nie jest recenzentem w eksperymencie, nie ja.
- **Skażenie:** modele mogą znać repozytorium Mutual Growth. Briefy dotyczą fikcyjnych organizacji. Przykład w [material.md](material.md) §6 jest spalony i nie jest liczony.
- **Sztuczność błędów P i I:** błędy zasadzone mogą być łatwiejsze lub trudniejsze niż naturalne. Dlatego osobno raportujemy klasę N.
- **Przewaga A przy klasie I:** autor może rozpoznać tekst, którego nie napisał. Raportujemy R_w osobno dla P i I.
- **Styl zdradza model mimo normalizacji:** sprawdzamy, czy oceniający zgaduje wariant powyżej losowości (pytanie kontrolne na końcu oceny).
- **Wersje modeli się zmieniają:** wynik dotyczy zapisanych wersji; replikacja w kolejnej generacji to kandydat na D4.
- **Jeden typ dokumentów** (normatywne, o współpracy i poufności): wyników nie uogólniamy na kod ani analizy.

## 10. Role
- **Prowadzący (człowiek):** tworzy klucz i briefy według [material.md](material.md), uruchamia sesje, mierzy czas, przechowuje klucz.
- **Oceniający:** człowiek albo trzeci model (§6.4).
- **Recenzenci protokołu przed rejestracją:** ChatGPT i człowiek.
- **Agenci-projektanci (Claude, ChatGPT)** nie oceniają wyników i nie widzą klucza przed ujawnieniem.

## 11. Stan
Nie uruchomiono. Najbliższy krok: review protokołu, potem próba sucha na spalonym przykładzie, by zmierzyć koszt człowieka i dopracować prompty. Rejestracja zamraża wersję po próbie suchej.
