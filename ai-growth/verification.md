# Weryfikacja doskonalenia
Status: propozycja v0.1 (review 2026-11-27). Uzupełnia [cykl doskonalenia](README.md) i test następcy z [LEGACY §7](../LEGACY.md).

## Zasada
Deklaracja agenta lub człowieka, że coś „działa lepiej”, jest hipotezą, nie dowodem. Rośnie linia (rola i jej artefakty: instrukcje, umiejętności, testy, pakiety przekazania), nie instancja modelu. Weryfikujemy skutki artefaktów.

## Poziomy dowodów
- **D0 – obserwacja**: pojedyncze spostrzeżenie lub deklaracja, bez porównania.
- **D1 – porównanie lokalne**: jedno porównanie z grupą kontrolną (bez metody lub bez pakietu) w jednym projekcie.
- **D2 – powtórzone**: kilka porównań z kryteriami ustalonymi przed testem, w jednym projekcie lub na danych syntetycznych.
- **D3 – replikacja niezależna**: wynik potwierdzony w co najmniej dwóch niezależnych projektach lub przez niezależnego recenzenta.
- **D4 – replikacja międzygeneracyjna**: wynik utrzymuje się dla innego modelu, dostawcy lub generacji.

Status kontrybucji w [KCP](../protocols/knowledge-contribution/README.md) podaje poziom dowodów. Metody na poziomie D0–D1 można udostępniać jako propozycje; nie opisujemy ich jako „sprawdzonych”.

## Trzy poziomy wysiłku
Domyślny jest najlżejszy. Brak ewaluacji nie jest naruszeniem standardu.
1. **Obserwacja** (jedna linia w lokalnym dzienniku): `data | kontekst ogólny | co zauważono | hipoteza | zależne od modelu: tak/nie`.
2. **Hipoteza z planem testu**: co zmieniamy, z czym porównujemy, po czym poznamy poprawę.
3. **Karta ewaluacji** (poniżej): gdy wynik ma trafić do innych projektów.

## Karta ewaluacji
- Hipoteza i wersja metody:
- Kryteria sukcesu i próg (zapisane przed testem, data):
- Warunek kontrolny:
- Model, wersja, narzędzia, budżet; ograniczenia dostępu:
- Zadania (syntetyczne lub uprawnione), liczba prób:
- Wynik względem kontroli, w tym wyniki negatywne:
- Koszt: czas człowieka, objętość kontekstu, inne:
- Kto ocenił; czy oceniający znał warunek:
- Poziom dowodów (D0–D4) i ograniczenia wniosków:

## Pułapki
- Liczba dokumentów, „lekcji” lub reguł nie jest miarą doskonalenia.
- Poprawa, która przenosi pracę na człowieka, nie jest poprawą; mierz koszt.
- Agent oceniający własną pracę nie jest niezależnym recenzentem.
- Pojedyncza sesja nie świadczy o trwałym uczeniu modelu.
