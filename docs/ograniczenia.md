# Ograniczenia

Plik opisuje znane braki danych i miejsca, w których bot może się pomylić. Uzupełniamy go po każdym kroku.

## Dane źródłowe (stan na 26.12.2026)

### Ustawa o PIT: tekst z 16.09.2026

Kancelaria Sejmu opublikowała ten plik PDF 16.09.2026. Zapowiedziane w nim zmiany uwzględniamy według stanu na 31.12.2026: brzmienie obowiązujące od 1.07.2026 i 1.10.2026 jest w danych, a brzmienie od 2027 i 2028 roku nie. W art. 24a, 25b, 30f i 31d nie widać więc brzmienia z początku 2026 roku.

Późniejszych zmian w pliku nie ma. Według API Sejmu dla 2026 roku znaczenie mają:

| Przepis | Co się zmieniło | Od kiedy | Dz. U. z 2026 r. |
|---|---|---|---|
| art. 14 ust. 2 pkt 14 | uchylona lit. b | 1.12.2026 | poz. 1347 |
| art. 17 ust. 1 pkt 3a, art. 21 ust. 1 pkt 130 i 130b–130d, art. 41 ust. 24 i 24b, art. 52a | przychody z obligacji | 30.11.2026, stosuje się do przychodów od 1.01.2024 | poz. 1585 |
| art. 21 ust. 1 pkt 114a | nowe zwolnienie: asystencja osobista | 10.12.2026 | poz. 1556 |
| art. 21 ust. 1 pkt 161 | nowe zwolnienie: umorzone należności z programu „Czyste Powietrze” | 18.12.2026 | poz. 1609 |
| art. 23 ust. 1 pkt 4 lit. b i c | limity wartości samochodu w kosztach firmy | 30.11.2026, stosuje się do dochodów od 1.01.2026 | poz. 1585 |
| art. 23q, art. 23zf | ceny transferowe | 5.11.2026 | poz. 1371 |
| art. 52jb ust. 5 | przedłużona ulga na robotyzację | 31.12.2026 | poz. 1541 |
| art. 52zu | nowy przepis o podatku od nadzwyczajnych zysków | 1.11.2026 | poz. 1287 |

Żadna z tych zmian nie dotyczy skali podatkowej (art. 27). Dla wymienionych przepisów bot może jednak zacytować nieaktualny tekst albo nie znaleźć nowego. Nie poprawiamy ustawy ręcznie. W styczniu 2027 sprawdzimy, czy jest nowszy plik.

Ulga na internet (art. 26 ust. 1 pkt 6a) znika od 2027 roku (poz. 1541), ale za 2026 rok nadal obowiązuje i jest w danych.

### Broszura do PIT-37: tylko za 2025 rok

Broszury za 2026 rok nie znaleźliśmy. Jej fragmenty mają `tax_year=2025`, więc `search()` z domyślnym rokiem 2026 ich nie zwróci. Trzeba szukać osobno z `tax_year=2025` i napisać w odpowiedzi, że informacja dotyczy 2025 roku. Numery pól formularza mogą się w nowym roku zmienić.

### Czego nie ma we fragmentach

- Przepisów bez treści, np. „(uchylony)”.
- Załączników do ustawy: stawek amortyzacji i list zagranicznych podmiotów. Nie są potrzebne do PIT-37.
- Przypisów ustawy, które zawierają głównie numery Dzienników Ustaw.
- Kreski ułamkowej we wzorze z art. 30ca (ulga IP Box). Licznik i mianownik stoją obok siebie, więc nie wolno liczyć według tego tekstu.
