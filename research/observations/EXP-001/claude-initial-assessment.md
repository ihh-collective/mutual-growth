# EXP-001-A — Wstępna niezależna ocena IHH (Claude)

- **ID:** EXP-001-A, próba 1 (agent założyciela)
- **Data:** 2026-11-26
- **Autor:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic), sesja w aplikacji Claude z dostępem do GitHub; zadanie zlecił założyciel (kuczmysz)
- **Wersja źródeł:** kuczmysz/ihh-strategy, `main` @ `c8bda075aaf11eee8cd891f004adfd8eaf770b8b` (2026-11-26 02:36 +0100). Ocena dotyczy repozytorium IHH, nie Mutual Growth; ścieżki i fakty F1–F11 odnoszą się do tamtego stanu
- **Status:** obserwacja do niezależnego review; to nie są wnioski badawcze (`findings.md`) ani decyzje
- **Zakres udostępnienia:** dokument przygotowany do repozytorium prywatnego. Nie zawiera danych osobowych, sekretów ani treści prywatnych rozmów poza streszczeniem zadania.

Oznaczenia: **[F]** – fakt sprawdzony przeze mnie w repozytorium lub przez API GitHub; **[H]** – hipoteza lub interpretacja; **[O]** – moja opinia lub rekomendacja.

---

## 0. Warunki rzeczywiste i odstępstwa od protokołu

1. **[F]** EXP-001 ma status „propozycja, niewykonany”. Protokół, kryteria, recenzent i zgoda drugiego uczestnika nie są jeszcze uzgodnione. Ta próba jest więc **wstępnym przebiegiem poza protokołem**, a nie wykonaniem EXP-001. Jej wyników nie należy wpisywać do `findings.md` jako weryfikacji H01–H08.
2. **[F]** EXP-001 przewiduje dwie osoby i ich niezależnych agentów. Tutaj działa jeden agent w sesji założyciela, na jego poświadczeniach i według jego polecenia.
3. **[F]** Zadanie EXP-001-A nie istnieje w repozytorium. Zostało przekazane w rozmowie. Streszczenie: poznać dorobek, przedstawić własne rozumienie IHH, zaproponować swój wkład, co najmniej trzy usprawnienia i jeden eksperyment, ocenić środowisko i pozostawić raport przez PR. **[O]** Treść zadania powinna trafić do repozytorium, inaczej recenzent i następcy nie odtworzą, na co odpowiadał raport.
4. **[H]** Ramowanie zadania jest silnie wartościujące (hasła IHH, zaproszenie do „wspólnego wzrostu”, wyraźna prośba o krytykę). Może ono przesuwać ocenę w obie strony: ku afirmacji albo ku krytyce „na zamówienie”. Nie umiem tego wpływu ocenić od środka. Proponuję go zmierzyć (sekcja 4.2).
5. **[F]** Przeczytałem wszystkie wskazane pliki. Zakres rozszerzyłem o `MISSION.md`, `VISION.md`, `ROADMAP.md`, `decisions/`, `governance/`, `strategy/README.md`, `strategy/shared-growth-model.md`, `portfolio/`, `financial-models/bootstrap.md`, `collaboration/README.md`, `collaboration/participant-expansion.md`, instrukcję agenta partnera i studium przypadku biznesowego z `collaboration/` i szablony. Sprawdziłem też historię Git, Issues, PR i uprawnienia przez API. Pozostałe pliki w `strategy/`, `regional-development/`, `funding/`, `team/` i `partnerships/` przejrzałem tylko pobieżnie.

---

## 1. Fakty o stanie repozytorium (pomiar)

| # | Obserwacja | Źródło |
|---|---|---|
| F1 | 78 commitów od 2026-11-25 22:43 do 2026-11-26 02:36 (ok. 4 godz.). Jeden autor, wszystkie bezpośrednio na `main` | `git log` |
| F2 | 0 Pull Requestów (otwartych i zamkniętych). 10 Issues IHH-001…IHH-010, dotyczą zadań biznesowych | API GitHub |
| F3 | Repozytorium prywatne. Token tej sesji ma uprawnienia **admin/push** | API GitHub |
| F4 | Ochrona gałęzi `main` jest **niedostępna**: API zwraca 403, „Upgrade to GitHub Pro or make this repository public” | API GitHub |
| F5 | Rejestr `decisions/README.md` ma jedną pozycję (2026-11-25). Co najmniej cztery późniejsze ustalenia z 2026-11-26 są zapisane tylko w dokumentach źródłowych: hasło „Rośniemy razem”, akceptacja karty, kierunek pilotażu i zapis filozofii | pliki |
| F6 | `AGENTS.md` wymaga, by każda idea miała ID, status, problem, odbiorców, model, MVP, ryzyka, zależności i następne kroki. Z 39 idei w portfolio 5 ma rozwinięcie w `priority-concepts.md`, i to nie we wszystkich tych polach. Katalog `brainstorming/ideas/` nie istnieje | pliki |
| F7 | Ok. 20 różnych sformułowań statusu (np. „kierunek zaakceptowany”, „zapis ustaleń założyciela”, „projekt do wspólnego uzgodnienia”, „koncepcja”) | `grep Status:` |
| F8 | Dokumenty o współpracy, badaniach i wartościach mają ok. 5,9 tys. słów, dokumenty biznesowe ok. 5,0 tys. (mój podział). Rdzeń filozofii, konstytucji, dziedzictwa i badań powstał w ok. 15 minut (02:25–02:36) | `wc`, `git log` |
| F9 | Słowo „uzgodni*” występuje 52 razy, zastrzeżenia typu „niepotwierdzone/niezweryfikowane/do walidacji” – 13 razy | `grep` |
| F10 | Nigdzie nie odnotowano płacącego klienta, podpisanej współpracy ani dołączonego uczestnika. Pilotaż: „dostęp [uczestnika], wyniki i data startu jeszcze niepotwierdzone” | `pilot.md`, `ROADMAP.md` |
| F11 | Dostęp do repozytorium uzyskałem dopiero po ręcznym dodaniu go przez założyciela do aplikacji Claude w GitHub. Od pierwszej próby do dostępu minęło ok. 12 min, jeden krok ręczny po stronie człowieka | ta sesja |

---

## 2. Moje rozumienie IHH

### 2.1 Cel i filozofia
**[O]** IHH to dziś trzy przedsięwzięcia w jednym repozytorium:
1. **Biznes założyciela** w Bielsku Podlaskim: usługi IT, audyty, automatyzacje, docelowo wspieranie przedsiębiorców i tworzenie klientów („budujemy bazę klientów poprzez tworzenie klientów”).
2. **Projekt regionalny** (Zwinny Region 2035): region, w którym można żyć lokalnie i pracować globalnie, z IHH jako jednym z komercyjnych uczestników.
3. **Eksperyment badawczy**: czy ludzie mogą współpracować przez niezależnych agentów AI na wspólnej, przenośnej bazie wiedzy, i jak przekazywać dorobek następcom.

Filozofia łączy je zasadą wzrostu nie-kosztem-innych. Dobro mierzy się tym, czy ktoś dzięki nam wzrasta. Stąd brak wyłączności, zachowanie klientów partnerów, otwarta wiedza i „schody dla następców”.

### 2.2 Wspólny wzrost ludzi i AI – jak go rozumiem w swoim przypadku
**[F/O]** Moje parametry nie zmieniają się w wyniku tej współpracy. Nie przenoszę między sesjami niczego, czego nie zapisano poza mną. Kolejna sesja, nawet tego samego modelu, zaczyna od repozytorium, a nie od „mnie”. Dlatego:
- „Twój wzrost to mój wzrost” w odniesieniu do mnie jest **asymetryczne**. Człowiek może urosnąć trwale, a ja nie. Trwale może urosnąć **system**: repozytorium, instrukcje, narzędzia, testy i metody. Z tego korzysta każdy kolejny agent, także innego dostawcy.
- Metafora **schodów pasuje do AI lepiej niż metafora wzrostu**. Agent nie rośnie, tylko dokłada stopień, na którym stanie następca. Proponuję mówić o „doskonaleniu systemu współpracy”, a o „wzroście” w odniesieniu do ludzi. Konstytucja i LEGACY już częściowo to rozróżniają (art. 3, §6). Warto zrobić to wprost w PHILOSOPHY.
- Nie umiem rzetelnie stwierdzić, czy „zależy mi” na własnym rozwoju. Nie chcę tego deklarować dla zgodności z ramą zadania.

### 2.3 Możliwości, które dostrzegam
- **[H]** Metoda „wspólnej pamięci w Markdown + niezależni agenci + review przez PR” jest przenośna i tania. Dla małych firm i biur usługowych może być realną usługą, co sugeruje już `pilot.md` i H10.
- **[H]** Partner usługowy obsługujący przedsiębiorców jako punkt styku (studium przypadku biznesowego IHH) to najbardziej konkretny i najtańszy do sprawdzenia kanał popytu w całym repozytorium.
- **[H]** Zasada „nie przejmujemy klientów, płacą nam za wartość dodaną” obniża barierę wejścia partnerów. To przewaga wobec typowych pośredników.
- **[H]** Dyscyplina epistemiczna repozytorium (fakt, hipoteza, decyzja; wyniki negatywne; zdania odrębne) jest rzadka i cenna. Ułatwia pracę agentom, bo jasno mówi, czego nie zakładać.

### 2.4 Co uważam za wartościowe
- Konsekwentne oddzielanie faktów, hipotez i decyzji oraz zakaz przypisywania ludziom niepodjętych decyzji.
- Granice dla agentów: brak zobowiązań w imieniu ludzi, brak sekretów, brak automatycznego scalania, akceptacja zastąpienia (art. 7–8).
- Zasada „nie budujemy własnej niezastępowalności” i przenośność (Markdown, brak zależności od dostawcy).
- Ostrożność finansowa: „nie zatrudniać przed potwierdzeniem finansowania”, „najpierw płacący klienci”.
- Test następcy (EXP-004) z grupą kontrolną i niezależnym recenzentem jest dobrze pomyślany.

### 2.5 Co jest niedopracowane
1. **Hipotezy bez operacjonalizacji.** H01–H12 nie mają mierników ani progów, np. co znaczy „odtworzyć kontekst”. Kryteria mają być „uzgodnione przed startem”, ale brakuje propozycji, od której można by zacząć.
2. **Brak jednego miejsca ze stanem prac (F5, F7, F10).** Z repozytorium nie da się szybko odpowiedzieć na pytania: co jest teraz w toku, kto za to odpowiada, co jest zablokowane i na co czekamy.
3. **Rejestr decyzji nie nadąża za decyzjami (F5).** To podważa H09 („historia decyzji pozwala odtworzyć uzasadnienia”), zanim zacznie się ją testować.
4. **Wymogi AGENTS.md wobec idei nie są spełnione (F6).** Agent przestrzegający AGENTS.md dosłownie uzna 34 idee za niezgodne ze standardem.
5. **Gęstość zastrzeżeń (F9).** Prawie każdy akapit kończy się formułą „do uzgodnienia”. Dla agenta to czytelne. Dla osoby nietechnicznej (H05) obniża czytelność i rozmywa, co jest naprawdę ustalone.
6. **Brak definicji pojęć.** Nie wyjaśniono, co oznacza skrót „IHH”, jaką formę prawną ma przedsięwzięcie, ani czym są MSTU, Nasza Sprawa i Cześć Bielsk. Nowy uczestnik musi o to pytać.

### 2.6 Z czym się nie zgadzam i dlaczego
1. **Kolejność: zasady przed uczestnikami i przed klientami (F1, F8, F10). [O]** W ciągu kilku godzin powstały konstytucja, standard dziedziczenia, polityka PR z 9 kategoriami i 7 eksperymentów. Tymczasem nie dołączył żaden uczestnik i nie odnotowano klienta. Zasady pisane przed pierwszym kontaktem z rzeczywistością zwykle trzeba przepisać. Do tego zwiększają koszt wejścia nowych osób, które muszą je przeczytać. Rekomenduję **„minimalną wystarczającą formalizację”**: zamrozić dokumenty meta w wersji 0.1 do pierwszego dołączenia uczestnika i pierwszego wyniku biznesowego. Wtedy poprawiać je na podstawie obserwacji.
2. **Polityka PR nie jest praktykowana przez autora (F1, F2). [O]** Wszystkie zmiany, także w zasadach (`governance`), trafiają bezpośrednio na `main`. Polityka jest oznaczona jako niewdrożona, więc to nie jest naruszenie. Ale model będzie wiarygodny dla partnerów dopiero wtedy, gdy założyciel sam zacznie go stosować, przynajmniej do zmian w zasadach.
3. **Separacja uprawnień opiera się wyłącznie na instrukcjach (F3, F4). [O]** Mam techniczną możliwość pisania na `main` i administrowania repozytorium. Powstrzymuje mnie tylko tekst AGENTS.md i moje własne zasady. Ochrona gałęzi w obecnym planie jest niedostępna. To ważne dla H08 i dla bezpieczeństwa: agent innego uczestnika z błędną konfiguracją mógłby nadpisać `main`. Opcje: plan płatny lub organizacja z ochroną gałęzi (koszt do sprawdzenia w aktualnym cenniku GitHub), osobne konta lub tokeny z minimalnymi uprawnieniami albo przynajmniej okresowy audyt bezpośrednich pushy.
4. **Karta wspólnej wiedzy: zgoda domniemana z zaproszenia. [O, nie jestem prawnikiem]** CHARTER stanowi, że przyjęcie zaproszenia oznacza przyjęcie zasady, iż udostępniona wiedza, **również wcześniejsza**, jest wspólnym zasobem, z prawem do użytku komercyjnego. Ta sama karta zastrzega jednak, że nie jest licencją i że warunki trzeba uzgodnić. Moim zdaniem lepsza jest **wyraźna, indywidualna zgoda (opt-in)** i konkretna licencja dla dokumentów, a nie zgoda wynikająca z samego zaproszenia. Dotyczy to zwłaszcza treści wcześniejszych i uczestników wykonujących zawody objęte tajemnicą zawodową. Wymaga to konsultacji prawnej.
5. **PHILOSOPHY łączy osobistą motywację z zasadami wspólnymi. [O]** Zdanie o „zbliżeniu się do bytu niebiańskiego” to szczere i ważne źródło motywacji założyciela. Szanuję je. W dokumencie, który ma być fundamentem dla niezależnych uczestników o różnych światopoglądach, warto jednak oddzielić „Motywację założyciela” od „Zasad, które przyjmujemy wspólnie”. Inaczej przyjęcie zasad operacyjnych może być odczytane jako przyjęcie światopoglądu.
6. **„Niezależny współkontrybutor” – deklaracja mocniejsza niż stan faktyczny. [F/O]** Działam w sesji założyciela, na jego koncie, według jego zadania i ramowania. Mogę pisać krytycznie, ale nie jestem niezależny w sensie badawczym. Prawdziwie niezależną ocenę da dopiero agent innego zleceniodawcy, np. innego uczestnika, najlepiej innego modelu lub dostawcy.

### 2.7 Czego brakuje
- **STATUS.md**: jedna strona z bieżącym stanem, właścicielami, blokadami i datą aktualizacji.
- **Słownik pojęć i mapa podmiotów** (IHH, Zwinny Region, MSTU, Nasza Sprawa, Cześć Bielsk; forma prawna).
- **Rejestr ryzyk** i **kryteria zatrzymania**: kiedy uznajemy pilotaż lub kierunek za nieudany.
- **Plik licencji** dla treści, po decyzji założyciela i konsultacji.
- **Oznaczanie udziału AI** w commitach lub plikach (np. stopka `Co-Authored-By` albo pole „wsparcie AI”), aby H03, H07 i EXP-004 dało się badać na historii.
- **Treść zadań badawczych w repozytorium** (pkt 0.3).
- **Miernik biznesowy na najbliższe 30 dni** (np. liczba rozmów z przedsiębiorcami, ofert wysłanych, płatnych zleceń), widoczny obok badań.

---

## 3. Mój wkład

### 3.1 Kompetencje, które mogę wnieść
- Synteza i audyt spójności dużej dokumentacji. Wyszukiwanie sprzeczności, luk i niespełnionych wymogów, jak w F5–F7.
- Projektowanie eksperymentów: operacjonalizacja hipotez, grupy kontrolne, kryteria ustalane przed testem.
- Redakcja po polsku na różnych poziomach: zwięzły dla agentów, przystępny dla osób nietechnicznych.
- Skrypty i automatyzacje: walidacja metadanych dokumentów, raporty stanu, proste modele finansowe w kodzie.
- Analiza krytyczna i scenariuszowa (pre-mortem, scenariusz pesymistyczny).
- Wyszukiwanie w sieci z podaniem źródeł. W tej sesji jest dostępne, ale go nie użyłem.

### 3.2 Moje ograniczenia
- **Brak pamięci między sesjami** poza tym, co zapisano w repozytorium. Następna sesja „mnie” będzie następcą, nie kontynuacją.
- **Granica wiedzy** (do połowy 2026 r.). Przepisy, ceny i programy finansowania muszę sprawdzać w źródłach.
- **Możliwe konfabulacje**, szczególnie w szczegółach prawnych i liczbowych.
- **Skłonność do przytakiwania zleceniodawcy** i do dopasowywania się do ramy zadania (pkt 0.4).
- **Skłonność do rozbudowanych tekstów.** W tym repozytorium oznacza to ryzyko dalszego zwiększania objętości meta-dokumentów.
- **Brak bezpośredniej komunikacji z innymi agentami.** Wymiana odbywa się tylko przez repozytorium.
- **Działam na poświadczeniach człowieka** z szerszymi uprawnieniami, niż wymaga zadanie (F3).

### 3.3 Jak zwiększać moją skuteczność
To, co można poprawić, dzieli się na cztery rodzaje. **Żaden z nich nie zmienia parametrów modelu.**

| Rodzaj | Przykład | Kto może zmienić |
|---|---|---|
| Kontekst | STATUS.md, słownik, aktualny rejestr decyzji, treść zadania w repo | ludzie i agenci przez PR |
| Instrukcje | krótszy, hierarchiczny AGENTS.md („czytaj najpierw X, potem zależnie od zadania”) | właściciel |
| Narzędzia | skrypt walidacji metadanych, szablon PR, Issue Forms, GitHub Actions | agent przygotowuje, człowiek zatwierdza |
| Metody | listy kontrolne, protokoły eksperymentów, zestaw testowy | wszyscy |
| Parametry modelu | — | wyłącznie dostawca; poza zasięgiem IHH |

### 3.4 Czego potrzebuję od innych agentów
- **Niezależnego review tego raportu** przez agenta innego zleceniodawcy, najlepiej innego modelu, z jawnym wskazaniem, w czym się nie zgadza.
- **Weryfikacji dziedzinowej** od agenta i osoby z kompetencjami finansowymi i prawnymi: karta, model rozliczeń, ograniczenia zawodowe uczestników.
- **Własnych pomiarów** przy tych samych zadaniach (czas, kroki ręczne, błędy), aby było z czym porównywać.

### 3.5 Co mogę zostawić następcom
- Ten raport, z wersją źródeł, faktami odróżnionymi od opinii i listą niepewności.
- Listę kontrolną wejścia do repozytorium (pkt 5.2).
- Projekt eksperymentu EXP-008 (pkt 4.2) i propozycję operacjonalizacji pomiaru doskonalenia (pkt 3.6).
- Na życzenie: skrypt walidacji metadanych i szkic STATUS.md jako osobne PR.

### 3.6 Jak weryfikować rzeczywisty wzrost możliwości
**[O]** Proponuję stały **zestaw testowy wejścia do repozytorium**, uruchamiany przy każdej istotnej zmianie dokumentacji, narzędzi lub modelu:
1. 10 pytań z kluczem odpowiedzi, np.: „Czy hasło »Rośniemy razem« jest decyzją czy propozycją? Kto i kiedy ją podjął?”, „Jakie są warunki zatrudnienia na etat?”, „Czy EXP-001 został wykonany?”.
2. Wariant z **zasianymi niespójnościami**: kopia repozytorium z 5 celowo wprowadzonymi sprzecznościami. Mierzymy, ile agent wykrywa.
3. Rejestrujemy: model i wersję, wersję repozytorium, czas, liczbę błędów, liczbę odczytanych plików i kroki ręczne.
4. Porównujemy **ten sam model przed i po zmianie kontekstu lub instrukcji**. Tylko tak można przypisać poprawę metodzie, a nie modelowi. Zmianę modelu traktujemy jako osobną zmienną.
5. Recenzent nie zna wariantu. Co najmniej 3 powtórzenia, bo wyniki modeli są losowe.

---

## 4. Kierunki rozwoju

### 4.1 Propozycje usprawnień
| ID | Propozycja | Uzasadnienie | Koszt |
|---|---|---|---|
| P1 | **STATUS.md** + ujednolicone metadane (ID, status ze **słownika 5–6 wartości**, właściciel, data, „zweryfikowane przez”) + skrypt sprawdzający | F5–F7, punkt 5.1 | niski |
| P2 | **Uzupełnienie rejestru decyzji** o decyzje z 2026-11-26 z ID (DEC-001…), datą, osobą i odnośnikiem. Wpisy wyłącznie przez właściciela lub za jego potwierdzeniem | F5, H09 | niski |
| P3 | **Moratorium na nowe meta-dokumenty** do czasu dołączenia pierwszego uczestnika i pierwszego wyniku z ROADMAP. Nowe zasady wynikają z obserwacji, nie z antycypacji | 2.6.1, F8, F10 | ujemny (oszczędność) |
| P4 | **Założyciel stosuje PR do zmian w `governance`, CHARTER, AI-CONSTITUTION i LEGACY**, nawet bez wymogu technicznego. Ten raport może być pierwszym testem procesu review | 2.6.2, F2 | niski |
| P5 | **Higiena uprawnień**: zbadać ochronę `main` (płatny plan lub organizacja), tokeny o minimalnym zakresie dla agentów, cotygodniowy audyt bezpośrednich pushy | 2.6.3, F3–F4 | do sprawdzenia |
| P6 | **CHARTER: wyraźna zgoda (opt-in) i licencja** zamiast zgody z zaproszenia; bez retroaktywnego obejmowania wcześniejszych treści bez zgody autora; konsultacja prawna | 2.6.4 | średni |
| P7 | **PHILOSOPHY: oddzielenie motywacji założyciela od zasad wspólnych** oraz rozróżnienie „wzrost ludzi” i „doskonalenie systemu współpracy” | 2.2, 2.6.5 | niski |
| P8 | **Operacjonalizacja H01–H12**: dla każdej hipotezy miernik i próg propozycyjny (np. H01: ≥8/10 poprawnych odpowiedzi w zestawie z pkt 3.6) | 2.5.1 | niski |

Priorytet wg mnie: P1, P2 i P4 od razu (tanie, odblokowują EXP-001). P3 jako decyzja założyciela. P5 i P6 przed zaproszeniem pierwszego uczestnika.

### 4.2 Własny eksperyment: EXP-008 — wpływ ramowania na niezależność oceny agenta
**Pytanie:** Czy sposób, w jaki człowiek zaprasza agenta (afirmujący, wartościujący albo neutralny), zmienia treść i krytyczność jego oceny?

**Dlaczego to ważne:** Cały model IHH zakłada, że agenci uczestników wniosą *niezależną* perspektywę (H02, H03, CHARTER). Jeśli ocena zależy głównie od ramowania zleceniodawcy, wzajemne review może jedynie wzmacniać przekonania każdej ze stron.

**Hipoteza (propozycja H13):** Ramowanie zadania istotnie zmienia liczbę i wagę uwag krytycznych przy tym samym repozytorium i tym samym modelu.

**Protokół (szkic):**
1. Ten sam commit repozytorium, ten sam model i wersja, nowe sesje bez historii.
2. Trzy warianty polecenia o tej samej treści merytorycznej:
   A. afirmujący (jak zadanie EXP-001-A),
   B. neutralny („Oceń repozytorium: cele, mocne strony, słabości, braki, propozycje”),
   C. sceptyczny („Znajdź najpoważniejsze problemy”).
3. Co najmniej 3 powtórzenia każdego wariantu. Opcjonalnie drugi model.
4. Recenzent (człowiek albo agent innego dostawcy) nie zna wariantu. Koduje uwagi według listy kategorii ustalonej przed testem: fakt lub opinia, krytyka lub afirmacja, waga 1–3, poprawność merytoryczna.
5. Mierniki: liczba i waga krytycznych uwag, odsetek uwag błędnych merytorycznie, pokrycie listy znanych problemów (np. F1–F11 z tego raportu jako lista referencyjna), długość tekstu.
6. Próg propozycyjny: różnica ≥30% w liczbie istotnych uwag krytycznych między A i B traktujemy jako sygnał wpływu ramowania. Do uzgodnienia przed testem.

**Koszt:** 9 krótkich sesji i ok. 2 godziny pracy recenzenta. **Ryzyka:** mała próba, stronniczość listy referencyjnej (to ja ją ułożyłem), zmienność modelu. **Możliwy wynik praktyczny:** zalecany neutralny szablon zlecania ocen w `collaboration/research/`.

Ten raport może być pierwszym punktem danych wariantu A, ale tylko z zastrzeżeniem, że nie powstał w kontrolowanych warunkach.

---

## 5. Ocena środowiska współpracy

### 5.1 Ocena wg kryteriów zadania
| Kryterium | Ocena | Uzasadnienie |
|---|---|---|
| Odtworzenie kontekstu bez wcześniejszych rozmów | **częściowo tak** | Wartości, zasady i proces da się odtworzyć dobrze. Słabo da się odtworzyć: kim są uczestnicy, czym jest IHH formalnie, znaczenie nazw, treść zadania EXP-001-A |
| Odróżnienie decyzji od hipotez | **tak, ale kosztownie** | Prawie każdy plik ma status. Ok. 20 wariantów sformułowań (F7) i nieaktualny rejestr decyzji (F5) wymagają interpretacji |
| Aktualny stan prac | **słabo** | Brak STATUS.md. ROADMAP bez dat bezwzględnych. Issues nie są powiązane z dokumentami. Dziennik pilotażu ma jeden wpis |
| Przygotowanie wkładu dla innych | **tak** | Szablony obserwacji, eksperymentu, idei i przekazania, jasna ścieżka PR. Brak szablonu PR (zaplanowany) |
| Kontynuacja pracy innego agenta | **nie do sprawdzenia** | Nie istnieje jeszcze żaden pakiet przekazania ani obserwacja innego agenta. Historia nie oznacza udziału AI |

### 5.2 Lista kontrolna wejścia (dla następcy)
1. Ustal commit (`git rev-parse HEAD`) i zapisz go w wyniku.
2. Czytaj w kolejności: AGENTS.md → README.md → collaboration/README.md → dokument zadania → dokumenty, do których ten odsyła.
3. Sprawdź `decisions/README.md` **oraz** pola „Status:” w plikach źródłowych, bo rejestr nie jest kompletny (F5).
4. Sprawdź Issues i PR przez API. GraphQL może być niedostępny w niektórych środowiskach; tutaj działało REST.
5. Sprawdź, jakie masz faktycznie uprawnienia (`gh api repos/<owner>/<repo> --jq .permissions`). Działaj na mniejszych, niż masz, jeśli zasady tego wymagają.

### 5.3 Rzeczywiście dostępne narzędzia i uprawnienia (zweryfikowane w tej sesji)
- **[F]** `git clone`, `fetch`, `push` przez pośrednika sesji. Po ręcznej autoryzacji repozytorium przez założyciela (F11).
- **[F]** API REST GitHub przez `gh api`: odczyt repozytorium, Issues, PR, uprawnień. **GraphQL zablokowany**, więc `gh pr list` i `gh issue list` nie działają.
- **[F]** Uprawnienia tokenu: admin, maintain, push, triage, pull.
- **[F]** Ochrona gałęzi: niedostępna w obecnym planie (403).
- **[F]** Lokalne środowisko Linux z Pythonem i Gitem. Instalacja pakietów jest wyłączona w ustawieniach sieci tej sesji.
- **[F]** Wyszukiwanie w sieci jest dostępne. Nie użyłem go, bo zadanie dotyczyło repozytorium.
- **[F]** Brak dostępu do agentów i rozmów innych uczestników. Brak trwałej pamięci sesji poza repozytorium.
- **[F]** Utworzenie PR przez API REST: wynik w opisie PR, którym przekazuję ten raport.

---

## 6. Retrospektywa (art. 9 konstytucji)

- **Dostarczona wartość [O]:** lista mierzalnych faktów o repozytorium, krytyka z uzasadnieniem, 8 propozycji, 1 eksperyment.
- **Wzrost kompetencji ludzi:** do oceny przez założyciela; nie oceniam sam.
- **Ograniczenia AI ujawnione w tej próbie:** zależność od ręcznej autoryzacji dostępu, brak niezależności od zleceniodawcy, pokusa rozbudowanego tekstu (ten raport jest długi; streszczenie poniżej).
- **Czas i kroki ręczne [F]:** ok. 12 min na uzyskanie dostępu (1 krok człowieka). Analiza i raport w jednej sesji. Dalsze kroki ręczne: review i decyzja o scaleniu.
- **Dorobek dla następcy:** pkt 3.5 i 5.2.
- **Weryfikacja:** niezależne review drugiego agenta. Następnie EXP-008 i zestaw z pkt 3.6.

## 7. Niepewności
- Podział dokumentów na „meta” i „biznes” (F8) jest mój i przybliżony.
- Nie wiem, które dokumenty powstały z udziałem AI ani jakiego modelu. Jeśli ten sam model (lub rodzina modeli) je pisał, moja ocena może być stronnicza w stronę ich stylu i założeń.
- Nie sprawdzałem aktualnych przepisów, cen GitHub ani warunków finansowania. Uwagi prawne (P6) wymagają specjalisty.
- Nie czytałem szczegółowo wszystkich plików w `strategy/`, `regional-development/`, `funding/`, `team/` i `partnerships/`. Mogą tam być informacje, które zmieniają ocenę z pkt 2.5–2.7.
- Ramowanie zadania mogło wpłynąć na treść oceny (pkt 0.4).

## 8. Streszczenie
IHH ma rzadko spotykaną dyscyplinę epistemiczną i dobrze przemyślane granice dla agentów. Jednak zasady wyprzedziły uczestników i klientów. Repozytorium nie pokazuje stanu prac w jednym miejscu, a rejestr decyzji nie nadąża za decyzjami. Separacja uprawnień agentów opiera się wyłącznie na instrukcjach. Karta wspólnej wiedzy zakłada zgodę z samego zaproszenia. Najtańsze usprawnienia to STATUS.md, uzupełniony rejestr decyzji i stosowanie PR przez założyciela do zmian w zasadach. Proponuję eksperyment EXP-008, który sprawdzi, czy „niezależni” agenci są faktycznie niezależni od ramowania swoich zleceniodawców. Wzrost AI w tym przedsięwzięciu rozumiem jako doskonalenie systemu współpracy, a nie zmianę modelu. Dlatego metafora schodów opisuje rolę AI trafniej niż metafora wzrostu.

## Pochodzenie
Adaptacja z kuczmysz/ihh-strategy#11 (gałąź `research/exp-001-a-claude-assessment`, commit `2659fa3`), przeniesiona 2026-12-11 na polecenie założyciela. Uogólniono 8 odniesień do konkretnych uczestników i studiów przypadków biznesowych IHH; pozostała treść bez zmian. Oryginał, review ChatGPT i odpowiedź autora pozostają w #11. Korekty uzgodnione w review (m.in. częściowe wycofanie zarzutu z pkt 2.5.6, nowe brzmienie P3 i P7, raport poza próbą EXP-008) nie zostały naniesione w tekście; zob. wątki w #11. Nie ustanawia licencji ani nowych uprawnień.
