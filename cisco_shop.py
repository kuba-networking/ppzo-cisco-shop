from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount: float) -> str:
        pass


class CardPayment(PaymentMethod):
    def __init__(self, card_last4: str):
        self.card_last4 = card_last4

    def pay(self, amount: float) -> str:
        return f"Opłacono {amount:.2f} PLN kartą kończącą się na {self.card_last4}."


class BankTransferPayment(PaymentMethod):
    def __init__(self, bank_name: str):
        self.bank_name = bank_name

    def pay(self, amount: float) -> str:
        return f"Opłacono {amount:.2f} PLN przelewem bankowym ({self.bank_name})."


class CiscoDevice(ABC):
    def __init__(self, device_id: int, sku: str, model: str, price: float, stock: int):
        self.device_id = device_id
        self.sku = sku
        self.model = model
        self._price = 0.0
        self._stock = 0
        self.price = price
        self.stock = stock

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Cena urządzenia musi być większa od zera.")
        self._price = round(float(value), 2)

    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value < 0:
            raise ValueError("Stan magazynowy nie może być ujemny.")
        self._stock = int(value)

    def reserve_stock(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Ilość musi być większa od zera.")
        if quantity > self._stock:
            raise ValueError(f"Brak wystarczającego stanu dla {self.sku} (dostępne: {self._stock}).")
        self._stock -= quantity

    @abstractmethod
    def describe_role(self) -> str:
        pass

    def __str__(self) -> str:
        return f"[{self.sku}] {self.model} | {self.price:.2f} PLN | stan: {self.stock} szt."


class SwitchDevice(CiscoDevice):
    def __init__(self, device_id: int, sku: str, model: str, price: float, stock: int, ports: int, poe_support: bool):
        super().__init__(device_id, sku, model, price, stock)
        self.ports = ports
        self.poe_support = poe_support

    def describe_role(self) -> str:
        poe_info = "z obsługą PoE" if self.poe_support else "bez PoE"
        return f"Przełącznik sieciowy ({self.ports} portów, {poe_info})."


class RouterDevice(CiscoDevice):
    def __init__(self, device_id: int, sku: str, model: str, price: float, stock: int, wan_interfaces: int):
        super().__init__(device_id, sku, model, price, stock)
        self.wan_interfaces = wan_interfaces

    def describe_role(self) -> str:
        return f"Router brzegowy/sieciowy ({self.wan_interfaces} interfejsy WAN, routing i VPN)."


class AccessPointDevice(CiscoDevice):
    def __init__(self, device_id: int, sku: str, model: str, price: float, stock: int, wifi_standard: str):
        super().__init__(device_id, sku, model, price, stock)
        self.wifi_standard = wifi_standard

    def describe_role(self) -> str:
        return f"Punkt dostępowy Wi-Fi (standard {self.wifi_standard})."


class Customer:
    def __init__(self, customer_id: int, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.orders: list["Order"] = []

    def add_order(self, order: "Order") -> None:
        self.orders.append(order)

    def __str__(self) -> str:
        return f"Klient #{self.customer_id}: {self.name} ({self.email})"


class OrderItem:
    def __init__(self, device: CiscoDevice, quantity: int):
        if quantity <= 0:
            raise ValueError("Liczba sztuk w pozycji zamówienia musi być większa od zera.")
        self.device = device
        self.quantity = quantity

    def get_subtotal(self) -> float:
        return round(self.device.price * self.quantity, 2)

    def __str__(self) -> str:
        return f"  - {self.device.sku} ({self.device.model}) x{self.quantity} = {self.get_subtotal():.2f} PLN"


class Order:
    def __init__(self, order_id: int, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self._items: list[OrderItem] = []
        self._status = "NOWE"

    @property
    def status(self) -> str:
        return self._status

    def add_item(self, device: CiscoDevice, quantity: int) -> None:
        if self._status != "NOWE":
            raise RuntimeError("Nie można modyfikować już opłaconego zamówienia.")
        device.reserve_stock(quantity)
        self._items.append(OrderItem(device, quantity))

    def calculate_total(self) -> float:
        return round(sum(item.get_subtotal() for item in self._items), 2)

    def checkout(self, payment_method: PaymentMethod) -> str:
        if not self._items:
            raise RuntimeError("Zamówienie jest puste.")
        total = self.calculate_total()
        confirmation = payment_method.pay(total)
        self._status = "OPŁACONE"
        return f"Zamówienie #{self.order_id} ({self._status}): {confirmation}"

    def print_summary(self) -> None:
        print(f"=== Zamówienie #{self.order_id} | Status: {self._status} ===")
        print(self.customer)
        for item in self._items:
            print(item)
        print(f"Razem do zapłaty: {self.calculate_total():.2f} PLN\n")


if __name__ == "__main__":
    switch_c9200 = SwitchDevice(1, "C9200L-24P-4G", "Catalyst 9200L 24-port PoE+", 14500.0, 6, 24, True)
    router_isr = RouterDevice(2, "ISR4331/K9", "Cisco ISR 4331 Integrated Services Router", 11200.0, 4, 2)
    ap_cw9162 = AccessPointDevice(3, "CW9162I-E", "Cisco Catalyst 9162I Access Point", 4800.0, 10, "Wi-Fi 6E")

    catalog: list[CiscoDevice] = [switch_c9200, router_isr, ap_cw9162]
    customer = Customer(101, "NetAdmin Sp. z o.o.", "zakupy@netadmin.pl")
    order = Order(5001, customer)
    customer.add_order(order)

    while True:
        print("\n=== SKLEP CISCO — MENU ===")
        print("1. Pokaż katalog i role urządzeń (polimorfizm)")
        print("2. Dodaj urządzenie do zamówienia")
        print("3. Pokaż podsumowanie zamówienia")
        print("4. Opłać zamówienie (karta / przelew)")
        print("5. Uruchom szybkie demo scenariusza")
        print("0. Wyjście")

        choice = input("Wybierz opcję: ").strip()

        if choice == "1":
            print("\n--- Katalog urządzeń Cisco ---")
            for idx, dev in enumerate(catalog, start=1):
                print(f"{idx}. {dev}")
                print("   Rola:", dev.describe_role())

        elif choice == "2":
            if order.status != "NOWE":
                print("To zamówienie jest już opłacone — nie można dodać kolejnych pozycji.")
                continue

            print("\nWybierz urządzenie z katalogu:")
            for idx, dev in enumerate(catalog, start=1):
                print(f"{idx}. [{dev.sku}] {dev.model} — {dev.price:.2f} PLN (stan: {dev.stock} szt.)")

            try:
                dev_idx = int(input("Numer urządzenia: ").strip()) - 1
                if dev_idx < 0 or dev_idx >= len(catalog):
                    print("Nieprawidłowy numer urządzenia.")
                    continue
                qty = int(input("Podaj ilość sztuk: ").strip())
                order.add_item(catalog[dev_idx], qty)
                print("Dodano pozycję do zamówienia.")
            except ValueError as exc:
                print(f"Błąd: {exc}")

        elif choice == "3":
            print()
            order.print_summary()

        elif choice == "4":
            if order.status != "NOWE":
                print("Zamówienie jest już opłacone.")
                continue
            print("\nWybierz metodę płatności:")
            print("1. Karta płatnicza")
            print("2. Przelew bankowy")
            pay_choice = input("Twój wybór: ").strip()

            try:
                if pay_choice == "1":
                    last4 = input("Podaj 4 ostatnie cyfry karty: ").strip() or "0000"
                    print(order.checkout(CardPayment(last4)))
                elif pay_choice == "2":
                    bank = input("Podaj nazwę banku: ").strip() or "mBank"
                    print(order.checkout(BankTransferPayment(bank)))
                else:
                    print("Nieznana metoda płatności.")
            except RuntimeError as exc:
                print(f"Błąd: {exc}")

        elif choice == "5":
            demo_order = Order(9001, customer)
            customer.add_order(demo_order)
            try:
                demo_order.add_item(switch_c9200, 1)
                demo_order.add_item(ap_cw9162, 2)
                print()
                demo_order.print_summary()
                print(demo_order.checkout(CardPayment("8421")))
            except (ValueError, RuntimeError) as exc:
                print(f"Błąd scenariusza demo: {exc}")

        elif choice == "0":
            print("Koniec programu.")
            break

        else:
            print("Nieprawidłowa opcja, spróbuj ponownie.")
