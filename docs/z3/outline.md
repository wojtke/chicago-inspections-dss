# Z3 — prezentacja i obrona: konspekt slajdów

Cel: ok. 12 slajdów na 10–12 minut + demo na żywo (3–4 min). Każdy punkt briefu LeON ma swój slajd
albo wyraźne miejsce. Liczby z Z1/Z2 (`docs/tech-report/data/numbers.tex`, `docs/z2/data/z2numbers.tex`).

| # | Slajd | Punkt briefu | Treść (krótko) | Mówi |
|---|---|---|---|---|
| 1 | Tytuł | — | Planowanie kontroli sanitarnych w Chicago; zespół; prowadzący | P |
| 2 | Problem i decydent | Problem, decydent, kontekst | Kierownik zespołu inspektorów; ~35 kontroli rutynowych dziennie, 7 481 zaległych lokali; pytanie decyzyjne | P |
| 3 | Istota rozwiązania | Istota rozwiązania | Ryzyko (model) → priorytet (AHP) → plan i trasy (OR-Tools) → kierownik zatwierdza; schemat procesu | W |
| 4 | Wartość | Wartość dla użytkownika i organizacji | Plan w kilka minut z uzasadnieniem; +5,0 dnia ogółem, +23,7 dnia dla dzieci i opieki; krótszy dojazd | P |
| 5 | Demo: przypadek | Przypadek decyzyjny; dane, kryteria, preferencje | Dzień 20.10.2026, 13 inspektorów, 24 wizyty obowiązkowe; wagi 0,57/0,29/0,14 | W |
| 6 | (demo na żywo) | Działanie systemu i interpretacja | Kierownik: plan → karta lokalu → zmiana wag → zatwierdzenie; inspektor: trasa → wynik | W |
| 7 | Interpretacja i wrażliwość | Interpretacja rekomendacji | Tabela strategii; wagi: sam ryzyko 6,5 / 5,8 dnia vs domyślne 4,9 / 23,7 | P |
| 8 | Wybory projektowe | Metody i narzędzia; architektura; ograniczenia i kompromisy | Hybryda; dlaczego AHP, VRP, Streamlit; kompromisy: trafność modelu, założenia tras, dane historyczne | P+W |
| 9 | Wdrożenie | Warunki, integracja, zmiany organizacyjne, role, ryzyka | Pilotaż w 1–2 rejonach; integracja z rejestrem kontroli i 311; kierownik zatwierdza; ryzyka: zaufanie, dryf modelu, sprawiedliwość | W |
| 10 | Ocena ekonomiczna i pozaekonomiczna | Koszty, korzyści, wskaźniki, zasadność | Koszty: wdrożenie, utrzymanie, szkolenie; korzyści: wcześniejsze wykrycie, mniej dojazdów; wskaźniki: dni do wykrycia, km/wizytę, obciążenie dzielnic | P |
| 11 | Dalszy rozwój | Dalszy rozwój projektu | Uczenie na wynikach z aplikacji; rzeczywiste czasy dojazdu; pilotaż i test A/B | W |
| 12 | Zespół i GenAI | Podział zadań, wkład, GenAI, człowiek a system | Kto co zrobił; jak używaliśmy GenAI i co sprawdzaliśmy; system proponuje, człowiek decyduje | P+W |

Do przygotowania obok: scenariusz demo (krok po kroku, plan B ze zrzutami), pytania i odpowiedzi do obrony.
