# Z3 — treść slajdów (wersja robocza)

Liczby z Z1/Z2: `docs/tech-report/data/numbers.tex`, `docs/z2/data/z2numbers.tex`.
P = Piotr, W = Wojciech.

## 1. Planowanie kontroli sanitarnych w Chicago (P)
System wspomagania decyzji dla kierownika zespołu inspektorów. Wojciech Jasiński, Piotr Iśtok · SWD 2026/27 · prowadzący: dr inż. Grzegorz Kunikowski.

## 2. Problem i decydent (P)
- Decydent: kierownik zespołu inspektorów Departamentu Zdrowia Publicznego Chicago.
- Codziennie ok. 76 kontroli, z czego prawie połowa obowiązkowa (skargi, licencje, kontrole ponowne).
- Na kontrole rutynowe zostaje ok. 35 wizyt dziennie, a zaległych lokali jest 7 481.
- Pytanie: które lokale skontrolować dziś, kto je odwiedzi i w jakiej kolejności, aby jak najwcześniej wykryć poważne uchybienia?

## 3. Istota rozwiązania (W)
Schemat: dane miasta → ryzyko (model) → priorytet (AHP: ryzyko, wrażliwość klientów, zaległość) → plan i trasy (OR-Tools) → kierownik zatwierdza → inspektorzy wpisują wyniki → historia lokali.
System proponuje, człowiek decyduje.

## 4. Wartość (P)
- Kierownik: plan dla całego zespołu w kilka minut, z uzasadnieniem każdej wizyty.
- Inspektor: trasa na dziś i powód każdej wizyty.
- Organizacja (symulacja 2025–2026, ten sam zespół): lokale z wynikiem negatywnym wykryte średnio 5,0 dnia wcześniej, placówki dla dzieci i opieki 23,7 dnia wcześniej; 1,7 zamiast 3,1 km na wizytę.
- Wynik symulacji wymaga potwierdzenia w praktyce.

## 5. Demo: przypadek decyzyjny (W)
- Dzień 20.10.2026, zespół 13 inspektorów, 24 wizyty obowiązkowe, 7 481 zaległych lokali.
- Kryteria i wagi domyślne: ryzyko 0,57, wrażliwość 0,29, zaległość 0,14 (AHP, CR = 0,00).
- Na żywo: plan dnia → karta lokalu → zmiana wag → zatwierdzenie → widok inspektora → wpis wyniku.

## 6. Interpretacja rekomendacji (W)
- Przykład: Great Buffet ma wyższe ryzyko niż szkoła (52% vs 43%), ale szkoła ma wyższy priorytet (0,69 vs 0,65) dzięki wrażliwości klientów.
- Wagi to wybór kierownika: samo ryzyko daje 6,5 dnia ogółem, ale tylko 5,8 dnia dla dzieci i opieki; wagi domyślne 4,9 i 23,7 dnia.

## 7. Wybory projektowe (P + W)
- Metody: gradient boosting z kalibracją (niepewny wynik), AHP (preferencje, kontrola spójności), problem tras z nagrodami (wybór i kolejność przy limitach czasu), równoważenie dzielnic.
- Narzędzia: Python, scikit-learn, OR-Tools, Streamlit, SQLite — jeden język, gotowe solvery, prototyp bez serwera.
- Architektura: dane → predykcja → preferencje → decyzja → interfejs; baza wyników zamyka pętlę.
- Kompromisy: umiarkowana trafność modelu (AUC 0,63) → człowiek zatwierdza; trasy skracają dojazd, ale częściowo osłabiają równoważenie dzielnic; czasy dojazdu przybliżone.

## 8. Wdrożenie (W)
- Warunki: dostęp do rejestru kontroli i zgłoszeń 311 na bieżąco; kierownicy gotowi pracować z propozycją planu.
- Integracja: import zgłoszeń i wyników z systemu departamentu zamiast danych historycznych; logowanie przez konta urzędu.
- Zmiany organizacyjne: pilotaż w 1–2 rejonach, plan zatwierdza kierownik, inspektorzy wpisują wyniki w aplikacji.
- Role: kierownik (wagi, zatwierdzenie), inspektor (wyniki), analityk (model co kwartał, audyt sprawiedliwości).
- Ryzyka: brak zaufania do „czarnej skrzynki” → uzasadnienia; dryf modelu → okresowa ocena; zarzut dyskryminacji → audyt dzielnic.

## 9. Ocena ekonomiczna i pozaekonomiczna (P)
- Koszty: integracja z systemami miasta, utrzymanie (serwer, aktualizacja modelu), szkolenie kierowników i inspektorów, monitoring. Narzędzia i dane są bezpłatne.
- Korzyści ekonomiczne (szacunek): krótszy dojazd o ok. 1,4 km na wizytę ≈ 49 km i ok. 2,5 h jazdy dziennie mniej, czyli czas na ok. 3 dodatkowe wizyty — jeśli różnica z symulacji przeniesie się na rzeczywiste trasy.
- Korzyści pozaekonomiczne: wcześniejsze wykrywanie zagrożeń (zwłaszcza dla dzieci i chorych), przejrzyste uzasadnienie decyzji, kontrola równego traktowania dzielnic.
- Wskaźniki efektów: dni do wykrycia lokalu z wynikiem negatywnym, odsetek wykrytych w pierwszej połowie okresu, km na wizytę, wskaźnik obciążenia kwintyli, odsetek planów zmienianych przez kierownika.
- Zasadność: niskie koszty, mierzalne korzyści; decyzja po pilotażu z grupą kontrolną.

## 10. Dalszy rozwój (W)
- Uczenie modelu na wynikach z aplikacji, nie tylko z danych miasta.
- Rzeczywiste czasy dojazdu i godziny otwarcia lokali.
- Pilotaż i porównanie z obecną kolejnością (test A/B).
- Podłączenie innego miasta: konfiguracja jest już oddzielona od kodu.

## 11. Zespół i GenAI (P + W)
- Piotr: model ryzyka, ocena na danych historycznych, audyt sprawiedliwości.
- Wojciech: moduł decyzyjny (AHP, trasy), architektura, aplikacja.
- GenAI: asystent Claude przy kodzie i redakcji tekstów, Gemini i GPT do przeglądu raportu; wszystko sprawdzaliśmy testami i w danych.
- Refleksja: GenAI przyspiesza pracę, ale łatwo o pewnie brzmiące błędy — dlatego liczby generują skrypty, a przeglądy weryfikowaliśmy w kodzie.
- Człowiek a system: system liczy i proponuje, kierownik decyduje i odpowiada za plan.
