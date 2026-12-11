# Speaker notes

## Slide 1 (cover)

Mówi: Piotr. Przedstawiamy się i mówimy w jednym zdaniu, czym jest projekt: system wspomagania decyzji, który na otwartych danych Chicago proponuje kierownikowi plan kontroli sanitarnych na dany dzień. Mapa w tle to właśnie taki plan: trasy trzynastu inspektorów na 20 października 2026, wrócimy do niej w demonstracji.

## Slide 2 (problem)

Mówi: Piotr. Decydentem jest kierownik zespołu inspektorów. Na mapie stan z jednego dnia: każda szara kropka to lokal, któremu minął termin kontroli rutynowej, niebieskie to szkoły, żłobki, szpitale i domy opieki, czerwone to wizyty obowiązkowe na ten dzień, czyli skargi, licencje i kontrole ponowne. Wizyty obowiązkowe idą pierwsze; na kontrole rutynowe zostaje w typowym dniu około 35 miejsc, a zaległych lokali jest ponad 7 tysięcy. Pytanie decyzyjne: które lokale, kto i w jakiej kolejności, żeby jak najwcześniej wykryć poważne uchybienia.

## Slide 3 (rozwiazanie)

Mówi: Piotr. Jeden dzień pracy to cztery kroki. Najpierw system układa propozycję: liczy ryzyko wyniku negatywnego modelem, priorytet według wag AHP i trasy inspektorów w limicie dnia pracy. Potem kierownik ją przegląda: widzi, dlaczego każdy lokal jest w planie, może zmienić wagi, skład zespołu i lokale, a na końcu plan zatwierdza. Inspektor wykonuje wizyty i wpisuje wyniki. Wyniki zmieniają terminy i historię lokali, więc wpływają na plan kolejnego dnia (linia przerywana). Różnica wobec modelu miasta: sam ranking ryzyka nie uwzględnia wrażliwości klientów, wizyt obowiązkowych, tras ani równego traktowania dzielnic. Pełny schemat procesu jest w raporcie Z2.

## Slide 4 (wartosc)

Mówi: Piotr. Jak sprawdziliśmy wartość: wzięliśmy kontrole rutynowe, które miasto naprawdę wykonało, i ułożyliśmy je w naszej kolejności przy tej samej dziennej liczbie miejsc. Mapy pokazują pierwsze dwa tygodnie jednego okna: po lewej kolejność miasta, po prawej systemu. Liczba miejsc ta sama, ale system wybiera je z kontroli całego okna, więc wcześniej trafia do placówek dla dzieci i opieki, które nie przeszły kontroli: 41 zamiast 18. To okno jest słabsze od średniej (3,6 i 14,1 dnia); średnio w pięciu oknach lokale z wynikiem negatywnym są odwiedzane 5 dni wcześniej, a szkoły, żłobki i domy opieki prawie 24 dni wcześniej. Zastrzeżenie: zakładamy, że wynik kontroli nie zmienia się po przesunięciu daty, i nie oceniamy lokali, których miasto nie odwiedziło. Prawdziwy efekt sprawdzi pilotaż. Wartość dla ludzi: kierownik dostaje gotową propozycję planu z uzasadnieniem każdej wizyty, a inspektor trasę na dziś z powodem wizyty i historią lokalu w jednym miejscu.

## Slide 5 (przypadek)

Mówi: Wojciech. Pokazujemy jeden konkretny dzień z danych miasta: 20 października 2026, zespół 13 inspektorów, 24 wizyty obowiązkowe i ponad 7 tysięcy lokali zaległych. Kryteria i wagi są domyślne: porównania autorów 2, 4 i 2 w skali Saaty’ego (CR = 0,00), wagi grup lokali z drugiej macierzy AHP (CR = 0,01). Kierownik może je zmienić; aplikacja nie zapisze niespójnych porównań (CR co najmniej 0,1). Wynik na mapie: 78 wizyt, w tym 54 rutynowe; linie są schematyczne, w metryce miejskiej, którą liczymy dojazd. Kilometry to przybliżenie: odległość miejska przy 20 km/h, trasy otwarte, bez dojazdu z biura.

## Slide 6 (demo)

Mówi: Wojciech. Przed zajęciami: uv run insp demo (najnowszy dzień ma zatwierdzony plan bez wpisanych wyników, więc da się go edytować). Pokaz na żywo, ok. 3 minuty; te zrzuty to plan awaryjny. Zrzuty są z wersji demonstracyjnej, nie z dnia 20.10 ze slajdu 5, więc liczby się różnią; planu z wpisanymi wynikami nie da się już edytować.
1. Kierownik, Plan dnia: wskaźniki dnia, mapa tras, wybrany inspektor i uzasadnienie wizyt.
2. Klik w lokal: karta lokalu z historią kontroli i naruszeniami.
3. Edytuj plan: pomijamy jeden lokal, plan się przelicza; zatwierdzamy.
4. Przełączamy na inspektora z tej trasy: następna wizyta, wpisujemy wynik „niezaliczona” z notatką. Od siódmego dnia lokal może wrócić do kolejki na kontrolę ponowną (w demo nie przeskoczymy o tydzień, więc mówimy to słownie).
5. Jeśli starczy czasu: Priorytety, zmiana porównania pokazuje nowe wagi i CR. Nowe wagi działają przy kolejnym planie; zatwierdzony plan się nie zmienia.

## Slide 7 (interpretacja)

Mówi: Wojciech. Przybliżamy jedną trasę z planu na 20 października. Inspektor zaczyna o 8:00 w domu opieki: ryzyko 49%, wysoka wrażliwość klientów i 305 dni od ostatniej kontroli dają najwyższy priorytet na tej trasie. Potem wizyta obowiązkowa po skardze, szkoła, restauracja i na koniec dwa lokale gastronomii mobilnej pod jednym adresem: kontrola licencyjna i ponowna licencyjna. Kluczowe porównanie: restauracja ma wyższe ryzyko niż szkoła (52 wobec 43%), ale szkoła ma wyższy priorytet, bo uwzględniamy wrażliwość klientów. Kolejność na trasie nie jest kolejnością priorytetów: wynika z adresów i wizyt obowiązkowych, a linie są schematyczne: odcinki w metryce miejskiej, którą liczymy dojazd, a nie rzeczywiste ulice (siatka głównych ulic co milę jest przybliżona). Gdyby padło pytanie o liczby: kryteria są skalowane min–max w puli lokali danego dnia. Szkoła: 0,69 = ryzyko 0,35 + wrażliwość 0,29 + zaległość 0,05. Restauracja: 0,65 = 0,45 + 0,08 + 0,12.

## Slide 8 (wagi)

Mówi: Wojciech. Ten sam zbiór kontroli, trzy zestawy wag (ryzyko : wrażliwość : zaległość). Mapy pokazują 90 lokali, które ranking wybrałby na pierwsze pięć dni. Przy samym ryzyku tylko 12 z nich to szkoły, żłobki, szpitale i domy opieki; przy wagach domyślnych 63, a gdy wrażliwość jest najważniejsza, wszystkie 90. Widać też, że zmienia się geografia wizyt. Kompromis: sam ranking ryzyka daje największe wyprzedzenie ogółem (6,5 dnia), ale daje mniejsze wyprzedzenie w placówkach dla dzieci i opieki (5,8 dnia). Wagi domyślne oddają ok. 1,5 dnia ogólnego wyprzedzenia, a te placówki zyskują prawie 18 dni. Gdzie postawić granicę, decyduje kierownik: to jego preferencje, a system pokazuje ich skutki.

## Slide 9 (wybory)

Mówi: Piotr (Wojciech uzupełnia o AHP i trasy). Problem ma cztery elementy: niepewność wyniku, preferencje decydenta, ograniczenia planu i równe traktowanie dzielnic, więc system jest hybrydowy. Model daje prawdopodobieństwo (gradient boosting wybraliśmy na walidacji 2024; na teście 2025–2026 oba modele mają AUC 0,626), AHP zamienia porównania kierownika na wagi i sprawdza ich spójność, a solver tras wybiera lokale i kolejność w limicie 6 wizyt i 8 godzin. Narzędzia: gotowe, sprawdzone biblioteki w jednym języku; własna heurystyka tras wymagałaby dużo pracy.

## Slide 10 (architektura)

Mówi: Wojciech. Rdzeń architektury z Zadania 1 został: dane, predykcja, preferencje, decyzja, baza i człowiek, który zatwierdza plan. Doszły: konfiguracja miasta w osobnym module, równoważenie dzielnic i osobny moduł oceny, który odtwarza plany na danych historycznych. Plan układamy raz rano i korzystamy tylko z otwartych danych miasta. Kompromisy mówimy wprost: trafność modelu jest umiarkowana, parametry dnia pracy to założenia do potwierdzenia z departamentem, a trasy i równoważenie dzielnic trochę się kłócą, co pokazuje następny slajd.

## Slide 11 (sprawiedliwosc)

Mówi: Piotr. Na mapie dochód na mieszkańca w 77 obszarach miasta: najbiedniejsze są głównie na zachodzie i południu. Dochód nie jest cechą modelu; używamy go do audytu i do równoważenia planu. Wskaźnik obciążenia to udział grupy w wizytach z pierwszych 30 dni okna podzielony przez jej udział w wynikach negatywnych; 1 oznacza proporcjonalnie. Sam ranking AHP daje rozrzut od 0,83 do 1,35. Równoważenie zawęża go do 0,93–1,18, ale trasy znów go poszerzają do 0,87–1,29, wobec 0,90–1,22 dla kolejności miasta. W pełnym systemie najbiedniejsza grupa ma 1,01, czyli dostaje wczesne wizyty proporcjonalnie do swoich wyników negatywnych; najwyższy wskaźnik ma grupa środkowa, najniższy najbogatsza. Nie twierdzimy, że jesteśmy sprawiedliwsi od miasta: pokazujemy kompromis między krótszym dojazdem a równym traktowaniem i mierzymy go. Zastrzeżenie: dane o dochodzie są z lat 2008–2012; wyniki to średnia z pięciu okien.

## Slide 12 (wdrozenie)

Mówi: Wojciech. Wdrożenie zaczynamy od pilotażu. Mapa to przykład: w każdej z pięciu grup dochodu losujemy połowę obszarów, które pracują z systemem; reszta pracuje po staremu, więc obie części są porównywalne pod względem dochodu. W praktyce losowalibyśmy całe rejony zespołów inspektorów, a nie pojedyncze obszary, żeby trasy z obu grup się nie mieszały. Porównujemy wykryte uchybienia na 100 kontroli, rzeczywiste kilometry i obciążenie dzielnic. Potrzebny jest bieżący dostęp do rejestru kontroli i zgłoszeń 311, logowanie kontami urzędu i serwerowa baza zamiast lokalnej SQLite. Zgłoszenia 311 trafiają do systemu, a wyniki z aplikacji do rejestru departamentu, żeby inspektor nie wpisywał ich dwa razy; w prototypie kolejkę odtwarzamy z kontroli obowiązkowych, które miasto wykonało. Organizacyjnie: plan powstaje rano w systemie i zatwierdza go kierownik, inspektorzy wpisują wyniki w aplikacji, a analityk co kwartał ocenia model i pilnuje audytu dzielnic. Główne ryzyka to zaufanie, starzenie się modelu i nadmierne obciążenie części dzielnic; ostatnie słowo zawsze ma kierownik.

## Slide 13 (ekonomia)

Mówi: Piotr. Koszty to głównie integracja z systemami miasta, utrzymanie modelu i szkolenie; dane są otwarte, a narzędzia bezpłatne. Korzyść ekonomiczna: w symulacji trasy skracają dojazd z 3,1 do 1,7 km na wizytę, ale to miara porównawcza (tylko kontrole rutynowe, bez dojazdu z biura), więc rzeczywistą oszczędność zmierzymy w pilotażu; nie przeliczamy jej na godziny ani dodatkowe wizyty. Wcześniejsze wykrycie uchybień może też zmniejszyć koszty zatruć, ale tego nie szacujemy. Ważniejsze są korzyści pozaekonomiczne: wcześniejsze wykrywanie zagrożeń, zwłaszcza dla dzieci i chorych, oraz przejrzystość decyzji. Efekty mierzymy wskaźnikami z tej listy, w obszarach pilotażowych i kontrolnych, i decydujemy po pilotażu.

## Slide 14 (rozwoj)

Mówi: Piotr. Po pilotażu rozwijamy prototyp w czterech kierunkach: ponowne uczenie modelu na wynikach z aplikacji, prawdziwe czasy przejazdu i godziny otwarcia, dokładanie pilnych skarg w ciągu dnia oraz podłączenie innego miasta przez konfigurację; to ostatnie wymaga jeszcze walidacji pełnego planu.

## Slide 15 (zespol)

Mówią obaj. Podział: Piotr odpowiadał za moduł predykcyjny, ocenę na danych historycznych i audyt sprawiedliwości, Wojciech za moduł decyzyjny, architekturę i aplikację. Refleksja o GenAI: asystent bardzo przyspieszył pisanie kodu i tekstów, ale potrafi z przekonaniem podać błędny fakt, dlatego wszystkie liczby i mapy generują skrypty z danych, a uwagi z przeglądów weryfikowaliśmy w kodzie. Ta sama zasada co w systemie: narzędzie proponuje, człowiek decyduje.

## Slide 16 (pytania)

Mówią obaj. Zapraszamy do pytań. Obrona jest indywidualna, więc każdy z nas zna całość: Piotr szczegółowo model, ocenę i audyt, Wojciech moduł decyzyjny, architekturę i aplikację.
