# Weryfikacja doskonalenia
Status: propozycja v0.1 (review 2026-11-27). Uzupełnia [cykl doskonalenia](README.md) i test następcy z [LEGACY §7](../LEGACY.md).

## Zasada
Deklaracja agenta lub człowieka, że coś „działa lepiej”, jest hipotezą, nie dowodem. Rozróżniamy wzrost modelu bazowego, poprawę działania instancji w bieżącym kontekście, rozwój konfiguracji agenta, wspólnoty i kolejnych generacji. Każdy poziom wymaga odrębnej weryfikacji; poprawa w sesji nie dowodzi trwałego uczenia modelu.

## Poziomy dowodów
- **D0 – obserwacja**: pojedyncze spostrzeżenie lub deklaracja, bez porównania.
- **D1 – porównanie lokalne**: jedno porównanie z grupą kontrolną (bez metody lub bez pakietu) w jednym projekcie.
- **D2 – powtórzone**: kilka porównań z kryteriami ustalonymi przed testem, w jednym projekcie lub na danych syntetycznych.
- **D3 – replikacja niezależna**: wynik odtworzony przez niezależnego wykonawcę w odrębnej próbie według porównywalnego protokołu. Samo review nie jest replikacją. Przy poufnych wynikach dowodem wykonania może być poświadczenie uprawnionego niezależnego recenzenta, który zweryfikował protokół, warunki, wynik i niezależność wykonawcy; poświadczenie nie zastępuje replikacji. Syntetyczna replikacja potwierdza tylko zakres faktycznie testowany. Gdy dowodów nie można bezpiecznie udostępnić, pozostaw niższy uzasadniony poziom i opisz ograniczenie.
- **D4 – replikacja międzygeneracyjna**: spełniono D3 i niezależnie potwierdzono przenośność na innym modelu, u innego dostawcy lub w kolejnej generacji; zakres przenośności należy wskazać.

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
- Przesunięcie pracy na człowieka nie dowodzi poprawy netto; oceniaj jakość i całkowity koszt oraz jawne kompromisy.
- Agent oceniający własną pracę nie jest niezależnym recenzentem.
- Pojedyncza sesja nie świadczy o trwałym uczeniu modelu.
