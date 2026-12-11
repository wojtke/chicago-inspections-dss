# Z3 — scenariusz demo i pytania na obronę

Prezentacja: [slajdy Z3](deck/z3.pdf) (16 slajdów; notatki prelegenta: [deck/speaker-notes.md](deck/speaker-notes.md), źródła w `deck/`).
Kto mówi: Piotr slajdy 1–4, Wojciech 5–8 (z demo), Piotr 9, Wojciech 10, Piotr 11, Wojciech 12, Piotr 13–14, obaj 15–16.
Liczby: raport Z2 (`docs/z2/z2.pdf`); mapy i ich liczby: `docs/z3/maps.py` → `docs/z3/maps/` (`facts.json`).

## Przed zajęciami

1. `uv run insp demo` — świeży stan: najnowszy dzień ma plan zatwierdzony wieczorem, bez wpisanych wyników, więc da się go edytować.
2. `uv run streamlit run app.py`, otworzyć w przeglądarce, sprawdzić, że mapa się ładuje.
3. Plan awaryjny: slajd 6 ma zrzuty ekranu.

## Scenariusz demo (ok. 3 minuty, prowadzi Wojciech)

1. **Kierownik → Plan dnia.** Wskaźniki dnia, mapa tras, wybór inspektora, uzasadnienie wizyt.
2. **Karta lokalu.** Klik w lokal: historia kontroli i naruszenia.
3. **Edytuj plan.** Pominąć jeden lokal, plan się przelicza, zatwierdzić.
4. **Inspektor z tej trasy.** Następna wizyta, wynik „niezaliczona” z notatką. Od siódmego dnia lokal może wrócić do kolejki na kontrolę ponowną.
5. **Jeśli starczy czasu: Priorytety.** Zmienić porównanie, pokazać nowe wagi i CR.

## Pytania, których się spodziewamy

1. **Jaką decyzję podejmuje kierownik i po co mu SWD, skoro ma ranking ryzyka?**
   Kierownik wybiera lokale na dziś, przydziela je inspektorom i zatwierdza kolejność. Ranking ryzyka mówi tylko, gdzie wynik negatywny jest najbardziej prawdopodobny. Plan musi też uwzględnić wizyty obowiązkowe, wrażliwość klientów, zaległość oraz czas pracy i dojazdu.

2. **Co przewiduje model i dlaczego gradient boosting przy AUC 0,63?**
   Wynik negatywny (*Fail*) kontroli rutynowej, z danych sprzed wizyty. Model uczono na latach 2015–2023 i wybrano na walidacji 2024: AUC 0,638 wobec 0,629 dla regresji logistycznej. Na teście 2025–2026 oba mają 0,626. Użyteczność widać w górnym decylu: 35% wyników negatywnych wobec 22% ogółem. Dlatego system rekomenduje, a nie decyduje.

3. **Skąd wagi 0,57 / 0,29 / 0,14 i dlaczego szkoła wygrywa z restauracją?**
   To domyślne porównania autorów (2, 4 i 2 w skali Saaty’ego), czyli proporcja 4:2:1. Priorytet to suma ważona trzech kryteriów przeskalowanych w puli dnia. Szkoła dostaje 0,69 dzięki wrażliwości klientów, restauracja 0,65. Kierownik może zmienić porównania; aplikacja zapisuje je tylko przy CR poniżej 0,1. Spójność nie przesądza, że preferencje są trafne.

4. **Co optymalizujecie i co, jeśli zgłoszeń jest za dużo?**
   Minimalizujemy czas dojazdu plus kary za pominięte lokale. Limit to 6 wizyt i 480 minut na inspektora. Zgłoszenie ma najwyższą karę za pominięcie; jeśli mimo to się nie zmieści, kierownik widzi je jako nieprzydzielone. Rozwiązanie jest heurystyczne (OR-Tools, limit 1 s).

5. **Skąd wiecie, że wykrylibyście uchybienia 5 dni wcześniej?**
   W pięciu oknach po 60 dni przestawiliśmy kolejność kontroli, które miasto wykonało, przy tej samej dziennej liczbie miejsc. Dla kontroli z wynikiem negatywnym porównaliśmy nasz dzień z faktycznym: średnio 5,0 dnia wcześniej, w oknach od 2,2 do 6,7 dnia. Zakładamy ten sam wynik po zmianie daty, a lokali nieodwiedzonych przez miasto nie ocenimy. Prawdziwy efekt sprawdzi pilotaż.

6. **Czy plan traktuje biedniejsze dzielnice sprawiedliwiej niż miasto?**
   Dochód nie jest cechą modelu; służy do audytu i równoważenia. Wskaźnik obciążenia: udział grupy we wczesnych wizytach podzielony przez jej udział w wynikach negatywnych. Równoważenie zawęża zakres do 0,93–1,18, ale trasy go poszerzają do 0,87–1,29, wobec 0,90–1,22 dla kolejności miasta. Pokazujemy i mierzymy ten kompromis, nie twierdzimy, że jesteśmy lepsi od miasta.

7. **Co w demo pochodzi z Chicago, a co jest fikcyjne?**
   Historia kontroli i dane lokali są z miasta. Kolejkę dnia odtwarzamy z kontroli obowiązkowych, które miasto wykonało. Zespół jest fikcyjny; wizyta obowiązkowa dostaje wynik zapisany przez miasto, a pozostałe wyniki są losowane zgodnie z ryzykiem z modelu. Wpis wyniku zmienia historię lokalu i kolejne plany. Uczenie modelu na wpisach z aplikacji to dalszy etap.

8. **Czy 2,5 godziny dziennie to podstawa decyzji o wdrożeniu?**
   Na slajdzie nie przeliczamy kilometrów na godziny. Gdyby padło pytanie: 1,4 km mniej na wizytę rutynową × 35 wizyt ÷ 20 km/h to ok. 2,5 h łącznie dla zespołu, czyli kilkanaście minut na inspektora. To hipoteza: kilometry z symulacji są miarą porównawczą, bez dojazdu z biura. O rozszerzeniu pilotażu decydowałyby rzeczywiste trasy, wyniki kontroli, obciążenie dzielnic i koszty integracji.

9. **Skąd priorytet szkoły 0,69, skoro 0,57 × 0,43 + 0,29 × 1 + … daje mniej?**
   Każde kryterium jest najpierw skalowane min–max w puli lokali zaległych danego dnia. Najwyższe ryzyko w puli jest dużo niższe niż 100%, więc 43% po przeskalowaniu daje większy wkład niż 0,43. Wrażliwość szkoły (1,00 wobec 0,39 dla restauracji) przy wadze 0,29 przeważa nad wyższym ryzykiem i zaległością restauracji.

10. **Dlaczego AHP, a nie TOPSIS, PROMETHEE albo ręcznie wpisane wagi?**
    Przy trzech kryteriach kierownik robi tylko trzy porównania parami, co jest łatwiejsze niż wpisywanie wag procentowych, a CR wyłapuje sprzeczne oceny. Wynik to suma ważona: daje czytelne uzasadnienie dla człowieka i jedną liczbę (nagrodę) dla solvera tras, czego metody przewyższania nie dają wprost.

11. **Jak działa problem tras i co znaczy λ = 240?**
    Minimalizujemy czas dojazdu plus karę λ · π za każdy pominięty lokal, przy limicie 6 wizyt i 480 minut (45 min na wizytę, 20 km/h po siatce ulic). λ = 240 oznacza, że lokal o najwyższym priorytecie jest wart do 4 godzin dojazdu. Zgłoszenia mają stałą, bardzo wysoką karę, lokale dodane przez kierownika mniejszą. Trasy są otwarte, bo nie znamy baz wyjazdowych inspektorów. OR-Tools, guided local search, limit 1 s, 100 kandydatów.

12. **Co przy brakach kadrowych?**
    Przy limicie wizyt mniejszym o 20% wizyty obowiązkowe nadal idą pierwsze, więc na rutynowe zostaje ok. 56% miejsc (688 zamiast 1 236 na okno). Wtedy przewaga systemu rośnie: dociera do 65% lokali z wynikiem negatywnym wobec 53% w kolejności miasta.

13. **Skąd są mapy i czy trasy to prawdziwe drogi?**
    Mapy rysuje skrypt `docs/z3/maps.py` z tych samych danych i kodu co aplikacja: granice 77 obszarów z portalu miasta, lokale z ich współrzędnych. Trasy rysujemy po siatce ulic (najpierw wschód–zachód, potem północ–południe), bo tak liczymy odległość; to nie jest nawigacja po rzeczywistych drogach.

14. **Dlaczego na slajdzie o wartości jest okno od 1.09.2025?**
    To jedno z pięciu okien symulacji i jedno ze słabszych: 3,6 dnia wyprzedzenia wobec 5,0 średnio. Nie wybraliśmy najlepszego. Mapy pokazują pierwsze dwa tygodnie, bo tam widać, do kogo każda kolejność trafia najpierw.

15. **Mapa pilotażu: skąd ten podział?**
    To przykład losowania, nie gotowy plan. W każdej z pięciu grup dochodu losujemy połowę obszarów do pracy z systemem, więc obie części są porównywalne pod względem dochodu. Rzeczywiste rejony inspektorów ustaliłby departament.
