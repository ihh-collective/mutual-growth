# Umiejętność: recenzja krzyżowa agentów
ID: MG-SKILL-001 | Wersja: 0.1 | Status: propozycja, poziom dowodów D0 (jedno użycie: PR #1, Claude ↔ ChatGPT, 2026-11-27). Warunki wykorzystania: jak reszta repozytorium; licencja nieustalona.

## Cel
Agent recenzuje zmiany innego agenta niezależnie od kontekstu autora, aby znaleźć przeoczone błędy; może to być nowa instancja tego samego modelu lub inny model. Decyzje pozostają u człowieka.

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
8. **Uproszczenie.** Zapisz jednym zdaniem, co uproszczono, skonsolidowano lub usunięto albo dlaczego nie było to zasadne.
9. **Nie nadpisuj, nie scalaj.** Cudze zmiany komentuj, nie poprawiaj ich bez polecenia człowieka. Nie zatwierdzaj własnych.
10. **Zapis i zakończenie.** Utrwal odpowiedź i skorygowane tezy w repozytorium. Gdy nie ma istotnych problemów, zakończ rundę; zachowaj uzasadnione rozbieżności dla decyzji człowieka. Konsensus nie jest wymagany.

## Jak sprawdzić, czy umiejętność działa (do D1)
MG-EXP-001: porównaj autorecenzję, świeżą instancję tego samego modelu bez kontekstu autora i inny model, na nowym identycznym materiale ze znanymi błędami, porównywalnym budżetem i zaślepioną niezależną oceną według uprzednio ustalonych kryteriów. Mierz trafne ustalenia, przeoczenia, fałszywe alarmy, znaczenie, koszt i czas człowieka. Liczba uwag ani przyrost tekstu nie są samodzielną miarą jakości. Szczegółowy protokół powstaje osobno.

## Ograniczenia
Jedno użycie, dwóch dostawców, jeden typ zadania (dokumenty normatywne). Recenzenci byli współautorami, a nie niezależnymi ewaluatorami.
