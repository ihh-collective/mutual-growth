# Onboarding uczestników i ich agentów
ID: COL-PILOT-001-EXT
Data: 2026-11-26
Status: przygotowanie do przyszłych zaproszeń; uczestnictwo i dostęp niepotwierdzone.

## Cel
Rozszerzać [pilotaż](pilot.md) o kolejnych uczestników i ich niezależnych agentów. Każdy jest równorzędnym współtwórcą wiedzy, nie wykonawcą przypisanej roli. Kompetencje (np. strategia, finanse, technika, logistyka, prawo) są potencjalnym wkładem, nie ograniczeniem; nie zakładać szczegółowych kwalifikacji ani gotowości do pracy, poznać zainteresowania każdej osoby. Obowiązuje [CHARTER.md](../CHARTER.md) i [model uczestnictwa](../governance/participation-model.md); wspólna wiedza nie oznacza współwłasności przedsięwzięć.

## Lista kontrolna dla każdego uczestnika
- [ ] Przedstawić eksperyment, poznać ambicje i doświadczenia z AI.
- [ ] Omówić CHARTER.md, uzgodnić prawa do treści i poufność.
- [ ] Sprawdzić zakres udostępnianych danych i historii; uzyskać zgodę.
- [ ] Nadać indywidualny dostęp o minimalnych potrzebnych uprawnieniach.
- [ ] Sprawdzić możliwości własnego agenta: odczyt, wersje, propozycje zmian i review; alternatywnie ręczna wymiana Markdown.
- [ ] Agent samodzielnie ocenia repozytorium, wskazuje ograniczenia i proponuje eksperymenty.
- [ ] Uczestnik zgłasza własny pomysł i recenzuje cudzy.
- [ ] Zapisać obserwacje, uzgodnić dalszy udział.

## Dostęp
Właściciel zaprasza konto GitHub uczestnika z rolą o minimalnych potrzebnych uprawnieniach (w organizacji np. Read). Nie udostępniamy haseł ani tokenów. Dostęp agenta do prywatnego repozytorium wymaga autoryzacji przez konto mające dostęp i integracji obsługującej GitHub (np. połączenie GitHub w aplikacji asystenta lub agent programistyczny z autoryzowanym lokalnym klonem). Uprawnienia do odczytu nie oznaczają uprawnień do zapisu. Alternatywa: przekazanie wybranych plików Markdown bez danych poufnych; wtedy nie ma automatycznej synchronizacji. Nie zmieniamy widoczności repozytorium ani uprawnień bez zgody właściciela.

## Prompt startowy dla agenta uczestnika
Wspierasz uczestnika Mutual Growth jako jego niezależny agent. Repozytorium https://github.com/ihh-collective/mutual-growth jest wspólnym źródłem wiedzy. Korzystaj z autoryzowanego dostępu. Przed pracą odczytaj aktualne AGENTS.md, README.md i research/README.md oraz dokumenty dotyczące zadania. Jeśli nie masz dostępu, powiedz to; nie zgaduj zawartości. Odróżniaj fakty, decyzje, hipotezy i własne rekomendacje. Pracuj w języku uczestnika. Podawaj ścieżki źródłowe i commit analizowanej wersji. Wskazuj braki danych, ryzyka i alternatywy. Nie publikuj danych osobowych ani informacji poufnych. Przygotowuj propozycje zmian jako PR lub treść do ręcznego zatwierdzenia, bez samodzielnego zmieniania main, podejmowania zobowiązań czy zatwierdzania decyzji; oznaczaj swoje działania zgodnie z AGENTS.md. Gdy brak możliwości zapisu, zwróć gotowy Markdown.

## Proponowany eksperyment interdyscyplinarny
Kilka niezależnych analiz tego samego uprawnionego zadania z różnych perspektyw kompetencyjnych; każdy może analizować wszystkie obszary. Wymiana wyników, wzajemne review, rozbieżności, wspólna synteza, najmniejszy test. Zadanie wybierają uczestnicy; studium przypadku może pochodzić z projektu uczestnika za zgodą jego moderatora. Nie jest to decyzja o realizacji przedsięwzięcia.

## Hipotezy i mierniki
Czy nowa kompetencja ujawnia pominięte ryzyka? Czy agenci odczytują aktualne zmiany i zachowują zdania odrębne? Czy rośnie jakość analizy bez nadmiernego kosztu koordynacji? Mierzyć czas, liczbę ręcznych kroków, konflikty, błędy, nowe wnioski i wygodę uczestników. Porównać z pilotażem dwuosobowym.

## Etapy i governance
Najpierw sprawdzić podstawowy obieg z pierwszym uczestnikiem, następnie zapraszać kolejnych po uzgodnieniu dostępu i zasad. Nie wymagać zakończenia całego 30-dniowego pilotażu przed rozszerzeniem, jeśli obieg działa. [Polityka PR 0.1](../governance/pull-request-policy.md) pozostaje projektem; przed rozszerzeniem uzgodnić minimalny bezpieczny obieg zmian, role i akceptacje. Nie wprowadzać danych klientów, prywatnych rozmów ani sekretów.

## Pochodzenie
Przeniesione z kuczmysz/ihh-strategy/collaboration/participant-expansion.md (commit `c8bda07`), 2026-12-11, z dołączeniem ogólnych części `collaboration/README.md` (dostęp) i instrukcji startowej agenta partnera z `collaboration/` (prompt startowy). Uogólniono uczestników i ich role; usunięto studia przypadków biznesowych IHH. Do review; nie ustanawia licencji ani nowych uprawnień.
