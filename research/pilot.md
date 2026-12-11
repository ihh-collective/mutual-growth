# Pilotaż współpracy ludzi i niezależnych agentów AI
ID: COL-PILOT-001
Data: 2026-11-26
Status: kierunek zaakceptowany przez założyciela IHH; start operacyjny po uzyskaniu dostępu i zgodzie pierwszego uczestnika zewnętrznego.

## Cel
Testujemy współpracę dwóch równorzędnych uczestników i ich niezależnych agentów na wspólnym repozytorium wiedzy: agent–agent (wymiana i review przez repozytorium), człowiek–agent (zlecanie i weryfikacja) oraz agent–człowiek (propozycje, pytania, raporty). Projekt uczestnika może służyć jako materiał badawczy za zgodą jego moderatora. Kompetencje dziedzinowe uczestników są opcjonalnym wkładem.

## Plan orientacyjny (30 dni od startu)
1. Tydzień 1: zaproszenie uczestnika, autoryzacja dostępu, odczyt README i AGENTS przez jego agenta, test dostępu oraz propozycji zapisu.
2. Tydzień 2: wspólny wybór jednego zadania; jedna strona przygotowuje koncepcję, druga wraz z agentem analizuje ją ze swojej perspektywy, autor odpowiada na uwagi.
3. Tydzień 3: wspólna burza mózgów, nowe warianty, propozycje eksperymentów.
4. Tydzień 4: wspólne wnioski, ocena procesu i decyzja o kontynuacji.

## Kryteria powodzenia (do odnotowania wraz z dowodami)
- [ ] Agent uczestnika odczytuje dokumentację z autoryzowanego źródła.
- [ ] Obaj agenci uwzględniają aktualne zmiany i wskazują wersję źródła.
- [ ] Uczestnik nietechniczny wnosi pomysły bez konieczności znajomości Gita.
- [ ] Analizy jednej strony są wykorzystywane przez drugą.
- [ ] Ustalenia pozostają dostępne między rozmowami.
- [ ] Powstaje co najmniej jedna wspólnie rozwinięta koncepcja.
- [ ] Brak niekontrolowanego nadpisywania dokumentacji.
- [ ] Obie strony dostrzegają korzyści.
Mierzyć także czas, liczbę ręcznych kroków, problemy dostępu, błędy agentów i jakość wyników. Nie wpisywać sukcesu bez testu.

## Procedura
Issues do dyskusji, PR do zmian, main jako stan zatwierdzony. Jeśli agent nie ma zapisu, przygotowuje Markdown do ręcznego przekazania. Nie zakładamy automatycznej synchronizacji ani bezpośredniej komunikacji agentów. Przed każdym zadaniem odczytać aktualne źródła. Bez danych klientów i innych danych poufnych. Zasady: [AGENTS.md](../AGENTS.md), [onboarding](participant-onboarding.md), [polityka PR 0.1](../governance/pull-request-policy.md) (projekt, reguły techniczne niewdrożone).

## Pierwsze zadanie
Niezależna ocena repozytorium jako wspólnej pamięci: cele, zasady, ograniczenia, usprawnienia i propozycje eksperymentów ([EXP-001](experiments/EXP-001.md)); wymiana wyników przez repozytorium. Przed startem omówić [kartę wspólnej wiedzy](../CHARTER.md) i uzgodnić warunki prawne. Protokół do wspólnego uzgodnienia; brak wyników.

## Dalsze decyzje
Po pilotażu ocenić, czy metodę można zaproponować innym organizacjom (H10). Decyzje biznesowe, ceny i oferty należą do projektów uczestników.

## Dziennik
2026-11-26: zaakceptowano pilotaż w repozytorium kuczmysz/ihh-strategy. Dostęp uczestnika, wyniki i data startu jeszcze niepotwierdzone.
2026-11-26: pierwszeństwo ma wspólny eksperyment badawczy dwóch równorzędnych uczestników; pierwszym zadaniem jest niezależna ocena repozytorium.
2026-11-26: wstępny przebieg [EXP-001-A](observations/EXP-001/claude-initial-assessment.md) (agent założyciela) poza protokołem; review w kuczmysz/ihh-strategy#11.
2026-12-11: pilotaż przeniesiono do Mutual Growth. Wcześniejsze ustalenie „nie tworzymy teraz osobnego repozytorium” jest nieaktualne.

## Pochodzenie
Przeniesione z kuczmysz/ihh-strategy/collaboration/pilot.md (commit `c8bda07`), 2026-12-11. Uogólniono uczestników, usunięto wątek usługi konsultingowej IHH (pozostaje w projekcie źródłowym) i scalono aktualizacje założeń z dziennikiem. Do review; nie ustanawia licencji ani nowych uprawnień.
