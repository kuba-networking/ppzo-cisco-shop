# Sklep z urządzeniami sieciowymi Cisco (OOP w Pythonie)

## 1. Opis tematu aplikacji
Aplikacja konsolowa w języku Python modelująca sklep z urządzeniami sieciowymi Cisco. Umożliwia przeglądanie katalogu sprzętu, sprawdzanie ról poszczególnych urządzeń, dodawanie wybranych pozycji do zamówienia z kontrolą stanu magazynowego, podgląd podsumowania zamówienia oraz jego opłacenie wybraną metodą płatności.

## 2. Lista klas, odpowiedzialności, właściwości i metody

* **`PaymentMethod` (klasa abstrakcyjna)**
  * *Odpowiedzialność:* definiuje wspólny kontrakt dla różnych metod płatności.
  * *Metody:* `pay(amount)` (abstrakcyjna).

* **`CardPayment`, `BankTransferPayment`**
  * *Odpowiedzialność:* realizują płatność odpowiednio kartą płatniczą lub przelewem bankowym.
  * *Właściwości:* `card_last4` / `bank_name`.
  * *Metody:* `pay(amount)`.

* **`CiscoDevice` (klasa abstrakcyjna)**
  * *Odpowiedzialność:* wspólny model urządzenia sieciowego Cisco, przechowujący podstawowe dane i chroniący cenę oraz stan magazynowy.
  * *Właściwości:* `device_id`, `sku`, `model`, `price` (`_price`), `stock` (`_stock`).
  * *Metody:* `reserve_stock(quantity)`, `describe_role()` (abstrakcyjna), `__str__()`.

* **`SwitchDevice`, `RouterDevice`, `AccessPointDevice`**
  * *Odpowiedzialność:* reprezentują konkretne typy sprzętu sieciowego wraz z ich parametrami i rolą w sieci.
  * *Właściwości:* dziedziczone po `CiscoDevice` oraz m.in. `ports`, `poe_support` (`SwitchDevice`), `wan_interfaces` (`RouterDevice`), `wifi_standard` (`AccessPointDevice`).
  * *Metody:* `describe_role()`.

* **`Customer`**
  * *Odpowiedzialność:* reprezentuje klienta sklepu oraz przechowuje listę jego zamówień.
  * *Właściwości:* `customer_id`, `name`, `email`, `orders`.
  * *Metody:* `add_order(order)`, `__str__()`.

* **`OrderItem`**
  * *Odpowiedzialność:* reprezentuje pojedynczą pozycję w zamówieniu i wylicza jej wartość.
  * *Właściwości:* `device`, `quantity`.
  * *Metody:* `get_subtotal()`, `__str__()`.

* **`Order`**
  * *Odpowiedzialność:* zarządza pozycjami zamówienia, statusem, sumą do zapłaty oraz procesem płatności.
  * *Właściwości:* `order_id`, `customer`, `_items`, `status` (`_status`).
  * *Metody:* `add_item(device, quantity)`, `calculate_total()`, `checkout(payment_method)`, `print_summary()`.

## 3. Relacje między klasami
* **Dziedziczenie :** `SwitchDevice`, `RouterDevice` i `AccessPointDevice` dziedziczą po `CiscoDevice`, a `CardPayment` i `BankTransferPayment` dziedziczą po `PaymentMethod`.
* **Kompozycja i kolekcja:** `Order` przechowuje kolekcję obiektów `OrderItem` (`_items`), które są tworzone na potrzeby konkretnego zamówienia.
* **Agregacja / asocjacja i przekazanie zależności:** `Order` powiązany jest z obiektem `Customer` (klient może mieć wiele zamówień w `orders`), a metoda `checkout(payment_method)` przyjmuje obiekt jako parametr metody (realizuje kontrakt `PaymentMethod`).
* **Identyfikatory:** główne encje posiadają unikalne identyfikatory (`device_id` oraz `sku` dla urządzeń, `customer_id` dla klienta, `order_id` dla zamówienia).

## 4. Cztery zasady OOP w projekcie
* **Enkapsulacja:** pola `_price` i `_stock` w `CiscoDevice` oraz `_items` i `_status` w `Order` są chronione i modyfikowane przez właściwości/metody z walidacją (m.in. brak ujemnej ceny czy stanu, blokada rezerwacji ponad dostępny stan, brak modyfikacji opłaconego zamówienia).
* **Dziedziczenie:** klasy `SwitchDevice`, `RouterDevice` i `AccessPointDevice` rozszerzają klasę bazową `CiscoDevice` o własne cechy i zachowania.
* **Polimorfizm:** wywołanie `dev.describe_role()` na różnych typach urządzeń w katalogu zwraca opis dopasowany do danego typu sprzętu, a `payment_method.pay(total)` realizuje płatność zależnie od wybranej klasy płatności.
* **Abstrakcja:** `CiscoDevice` oraz `PaymentMethod` (z modułu `abc`) narzucają wymagane metody (`describe_role`, `pay`), ukrywając szczegóły ich realizacji w klasach pochodnych.

## 5. Wykorzystanie AI
AI było wykorzystywane jako wsparcie przy analizie tematu, porządkowaniu struktury klas i relacji OOP, dopracowaniu menu konsolowego oraz redagowaniu dokumentacji. Cały kod został przeanalizowany i przetestowany lokalnie.
