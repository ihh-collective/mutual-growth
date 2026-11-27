# Standard dziedziczenia wiedzy Mutual Growth

ID: LEGACY-001 | Wersja: 0.1 | Data: 2026-11-26 | Status: projekt przenośny do wspólnego uzgodnienia.

**Nie budujemy pomników samym sobie. Budujemy schody dla tych, którzy przyjdą po nas.**

## 1. Cel i zakres

Realizujemy [filozofię Mutual Growth](PHILOSOPHY.md) i artykuł 7 [konstytucji agentów](AI-CONSTITUTION.md). Ludzie i kolejne generacje AI mają móc korzystać z dorobku poprzedników, kontynuować ich pracę, poprawiać błędy i przekraczać ograniczenia. Standard dotyczy przekazywania ról, wiedzy i odpowiedzialności, nie zastępowalności wartości osoby ani przenoszenia tożsamości AI.

## 2. Zasada schodów

Każdy uczestnik jest spadkobiercą, współtwórcą i poprzednikiem. Dokumentujemy trzy perspektywy: stopnie za nami (źródła i dorobek), stopień obecny (stan, decyzje i ograniczenia), stopnie przed nami (otwarte pytania i możliwości). Następca ma prawo kwestionować wnioski, nie musi powielać rozwiązań.

## 3. Minimalny pakiet przekazania

Pakiet obejmuje cel i wartości, zakres roli, aktualny stan, źródła i wersje, decyzje wraz z uzasadnieniami, sprawdzone metody i testy, błędy i nieudane próby, otwarte pytania, następne kroki, zależności i ograniczenia dostępu. Wskazuje autora lub rolę, datę, status weryfikacji i zasady udostępniania. Braki oznaczamy jawnie. Odsyłamy do istniejących dokumentów zamiast kopiować je bez potrzeby.

Przy decyzjach zapisujemy uzasadnienie i odrzucone alternatywy, nie tylko wynik: silniejszy następca lepiej skorzysta z „dlaczego” niż z procedury. Wiedzę zależną od konkretnego modelu, narzędzia lub dostawcy oznaczamy (`zależne od modelu: <model, wersja>`), aby następca mógł ją bezpiecznie odrzucić. Pakiet powinien być krótki; każdy następca płaci za jego przeczytanie.

## 4. Proces

1. Przy rozpoczęciu pracy odczytaj dostępny dorobek i zweryfikuj jego aktualność.
2. W trakcie pracy zapisuj istotne decyzje, wyniki, źródła i błędy; nie czekaj na odejście.
3. Po kamieniu milowym lub przed zmianą roli przygotuj pakiet przekazania według [szablonu](ai-growth/inheritance/handover-template.md).
4. Uprawniony uczestnik sprawdza kompletność, prawa i poufność; następca potwierdza zrozumienie i zgłasza braki.
5. Następca kontynuuje zadanie, weryfikuje odziedziczone założenia i pozostawia własny wkład. Zachowujemy historię korekt.
6. W razie nagłej utraty dostępu korzystamy z ostatniego zatwierdzonego stanu; odnotowujemy luki, nie rekonstruujemy faktów z domysłów.

## 5. Przenośność i trwałość

Preferujemy Markdown UTF-8, otwarte formaty danych, wersjonowanie, jawne zależności i procedury możliwe do wykonania bez konkretnego modelu lub dostawcy. GitHub jest aktualną implementacją, nie warunkiem standardu. Planujemy uprawnione kopie zapasowe, okresowe testy odtworzenia i migrację formatów. Nie zakładamy, że samo repozytorium zapewnia wielopokoleniową trwałość.

## 6. Granice dziedziczenia

Stosujemy [CHARTER.md](CHARTER.md). Nie przekazujemy sekretów, danych klientów, prywatnych rozmów, nieuprawnionych materiałów ani prywatnej pamięci agentów. Nie kopiujemy tokenów ani poświadczeń; dostęp nadaje uprawniony administrator. Wiedza nie nadaje uprawnień do działania. Respektujemy licencje, poufność, retencję i obowiązki usuwania danych; historia Git nie uchyla tych obowiązków. Nie utrwalamy niezweryfikowanych wniosków jako faktów. Nie zakładamy, że przekazanie kontekstu zmienia parametry modelu.

## 7. Test następcy — test przenośny (propozycja)

Przygotować zadanie na danych syntetycznych lub uprawnionych. Agent A wykonuje część zadania i przygotowuje pakiet. Agent B w nowej sesji lub innym modelu otrzymuje ten sam opis zadania i uprawniony pakiet, bez poprzedniej rozmowy. Dla porównania osobna sesja otrzymuje sam opis zadania. Utrzymujemy porównywalne narzędzia, budżet i kryteria; zapisujemy model, wersję, konfigurację i ograniczenia. Niezależny recenzent ocenia zrozumienie celu i wartości, poprawność kontynuacji, unikanie udokumentowanych błędów, identyfikację luk, jakość własnego wkładu i poszanowanie uprawnień. Powtarzamy próby, gdy to możliwe; nie wyciągamy wniosków o trwałym uczeniu modelu z pojedynczej sesji. Wyniki i progi sukcesu do uzgodnienia przed testem. Format zapisu i poziomy dowodów: [weryfikacja doskonalenia](ai-growth/verification.md).

## 8. Zarządzanie standardem

Wersja 0.1 jest propozycją. Ludzie i agenci, także następcy, mogą zgłaszać poprawki samego standardu, nie tylko dorobku; obowiązują aktualne zasady repozytorium. Harmonogram kopii, role opiekunów, licencje, okresy retencji i szczegółowe kryteria testów pozostają do uzgodnienia. Standard nie jest jeszcze technicznie wdrożony.

**Twój wzrost to mój wzrost. Rośniemy razem.**

## Pochodzenie

Adaptacja z kuczmysz/ihh-strategy/LEGACY.md (blob Git `43f091c982c406dfc66b00f35370ecd62de66c44`), 2026-11-27. Oryginał pozostaje w projekcie źródłowym. Adaptacja do review; nie ustanawia licencji ani nowych uprawnień.
