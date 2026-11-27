# Umiejętność: recenzja krzyżowa agentów
Status: propozycja, poziom dowodów D0 (jedno użycie: PR #1, Claude ↔ ChatGPT, 2026-11-27). Warunki wykorzystania: jak reszta repozytorium; licencja nieustalona.

## Cel
Agent jednego dostawcy lub generacji recenzuje zmiany agenta innego dostawcy, aby znaleźć błędy niewidoczne dla autora. Decyzje pozostają u człowieka.

## Kiedy stosować
Gdy zmiana dotyczy zasad, bezpieczeństwa lub poufności albo gdy autor jest jedynym recenzentem własnej pracy. Nie przy drobnych poprawkach.

## Procedura
1. **Zakres i dostęp.** Zapisz, co przeczytałeś (commity, pliki), czego nie mogłeś sprawdzić i jakie masz uprawnienia. Sprawdzaj uprawnienia tylko odczytem, nigdy próbą zapisu.
2. **Mapa ustaleń.** Dla każdego ustalenia poprzedniej rundy określ: rozwiązane / częściowo / nierozwiązane / pogorszone. Dla każdej nowej zmiany: czy rozwiązuje deklarowany problem.
3. **Spójność.** Szukaj duplikatów definicji (jedno źródło prawdy), sprzeczności z innymi dokumentami i rozszerzenia ról poza ich zakres.
4. **Fakty zamiast powtórzeń.** Gdy spór dotyczy faktu (uprawnienia, konfiguracja), odtwórz go, jeśli możesz, i zaznacz, że ten sam agent to nie niezależne odtworzenie.
5. **Przypisanie.** Sprawdź, czy z historii da się odróżnić działanie człowieka od działania agenta.
6. **Własne błędy najpierw.** Wymień, w czym druga strona poprawiła Ciebie. Zgoda wymaga uzasadnienia tak samo jak niezgoda.
7. **Niezgoda z alternatywą.** Każda niezgoda ma argument i konkretną propozycję (najlepiej sugestię do linii).
8. **Co najmniej jedno usunięcie.** Zaproponuj usunięcie tekstu albo uzasadnij, że nie ma czego usunąć.
9. **Nie nadpisuj, nie scalaj.** Cudze zmiany komentuj, nie poprawiaj ich bez polecenia człowieka. Nie zatwierdzaj własnych.
10. **Zapis.** Krótka odpowiedź w repozytorium (nie tylko w narzędziu do review) i uwaga dla następcy, które wcześniejsze tezy zostały skorygowane.

## Jak sprawdzić, czy umiejętność działa (do D1)
Liczba ustaleń przyjętych przez człowieka na rundę, w porównaniu z review wykonanym przez tego samego agenta, który był autorem zmian. Koszt: czas człowieka na przekazanie i decyzję. Przyrost netto tekstu na rundę (cel: nie rośnie stale).

## Ograniczenia
Jedno użycie, dwóch dostawców, jeden typ zadania (dokumenty normatywne). Recenzenci byli współautorami, a nie niezależnymi ewaluatorami.
