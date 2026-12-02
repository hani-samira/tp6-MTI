"""TP6 - Partie 6 (questions supplementaires OPTIONNELLES, livre p.91): agence de tourisme.

Exigences                                              -> Pattern
  - facade pour les services sous-traites                -> FACADE   (TouristAgency)
    (transport, hebergement, restauration)
  - plusieurs strategies par service (budgets)           -> STRATEGY (Economy / Standard / Luxury)
  - paiement en dinars des services a l'etranger         -> ADAPTER  (EuroServiceAdapter)
  - controle d'acces aux ressources, pas de doublons     -> SINGLETON (BookingRegistry)
  - annulation d'une reservation                         -> MEMENTO  (Caretaker)

Diagrammes de classes (texte) :
  TouristAgency --> TransportService / HotelService / MealService   (Facade)
  Service --> PricingStrategy <|-- Economy, Standard, Luxury        (Strategy)
  EuroService <-- EuroServiceAdapter --|> Service                   (Adapter)
  BookingRegistry (instance unique)                                 (Singleton)
  Booking --> BookingMemento ; Caretaker garde l'historique         (Memento)

Lancer :  py workshop6/part6_tourist_agency.py
"""
from abc import ABC, abstractmethod


# ----------------------------------------------------------------------
# SINGLETON : un seul registre des reservations -> pas de chevauchement
# ----------------------------------------------------------------------
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in SingletonMeta._instances:
            SingletonMeta._instances[cls] = super().__call__(*args, **kwargs)
        return SingletonMeta._instances[cls]


class BookingRegistry(metaclass=SingletonMeta):
    def __init__(self):
        self.reserved = set()                 # {(ressource, jour)}

    def is_free(self, resource, day):
        return (resource, day) not in self.reserved

    def reserve(self, resource, day):
        if not self.is_free(resource, day):
            raise ValueError(f"{resource} deja reserve le jour {day}")
        self.reserved.add((resource, day))

    def release(self, resource, day):
        self.reserved.discard((resource, day))

    def clear(self):
        self.reserved.clear()


# ----------------------------------------------------------------------
# STRATEGY : prix selon le budget du client
# ----------------------------------------------------------------------
class PricingStrategy(ABC):
    name = ""

    @abstractmethod
    def price(self, base):
        pass


class Economy(PricingStrategy):
    name = "economy"

    def price(self, base):
        return base * 0.7


class Standard(PricingStrategy):
    name = "standard"

    def price(self, base):
        return base


class Luxury(PricingStrategy):
    name = "luxury"

    def price(self, base):
        return base * 2.2


# ----------------------------------------------------------------------
# Services sous-traites (sujets de la facade)
# ----------------------------------------------------------------------
class Service(ABC):
    resource = ""
    base_price_da = 0

    @abstractmethod
    def cost_da(self, strategy):
        """Prix en dinars selon la strategie."""


class TransportService(Service):
    resource, base_price_da = "bus", 8000

    def cost_da(self, strategy):
        return strategy.price(self.base_price_da)


class HotelService(Service):
    resource, base_price_da = "hotel", 15000

    def cost_da(self, strategy):
        return strategy.price(self.base_price_da)


class MealService(Service):
    resource, base_price_da = "restaurant", 5000

    def cost_da(self, strategy):
        return strategy.price(self.base_price_da)


# ----------------------------------------------------------------------
# ADAPTER : service a l'etranger facture en euros -> interface en dinars
# ----------------------------------------------------------------------
class ForeignHotelEUR:
    """ADAPTEE : API etrangere qui ne connait que l'euro."""
    resource = "hotel-paris"

    def price_eur(self, tier):
        return {"economy": 60, "standard": 120, "luxury": 300}[tier]


class EuroServiceAdapter(Service):
    RATE_DA_PER_EUR = 145.0                    # taux fixe pour l'exemple

    def __init__(self, foreign):
        self.foreign = foreign
        self.resource = foreign.resource

    def cost_da(self, strategy):
        return self.foreign.price_eur(strategy.name) * self.RATE_DA_PER_EUR


# ----------------------------------------------------------------------
# MEMENTO : annuler une reservation
# ----------------------------------------------------------------------
class BookingMemento:
    def __init__(self, items):
        self._items = tuple(items)

    def items(self):
        return list(self._items)


class Booking:
    """Originator : l'etat = la liste (ressource, jour, prix)."""

    def __init__(self):
        self.items = []

    def save(self):
        return BookingMemento(self.items)

    def restore(self, memento):
        self.items = memento.items()

    def total(self):
        return sum(price for _, _, price in self.items)


class Caretaker:
    def __init__(self, booking):
        self.booking = booking
        self.history = []

    def snapshot(self):
        self.history.append(self.booking.save())

    def undo(self, registry):
        if not self.history:
            return False
        previous = self.history.pop()
        kept = previous.items()
        for item in self.booking.items:                      # libere ce qui est annule
            if item not in kept:
                registry.release(item[0], item[1])
        self.booking.restore(previous)
        return True


# ----------------------------------------------------------------------
# FACADE : un seul point d'entree pour le client de l'agence
# ----------------------------------------------------------------------
class TouristAgency:
    def __init__(self, strategy=None):
        self.strategy = strategy or Standard()
        self.services = {"transport": TransportService(), "hotel": HotelService(),
                         "meal": MealService(), "hotel_abroad": EuroServiceAdapter(ForeignHotelEUR())}
        self.booking = Booking()
        self.caretaker = Caretaker(self.booking)
        self.registry = BookingRegistry()

    def book(self, name, day):
        service = self.services[name]
        self.registry.reserve(service.resource, day)         # leve ValueError si doublon
        self.caretaker.snapshot()
        self.booking.items.append((service.resource, day, service.cost_da(self.strategy)))

    def cancel_last(self):
        return self.caretaker.undo(self.registry)

    def set_budget(self, strategy):
        self.strategy = strategy


def main():
    BookingRegistry().clear()
    agency = TouristAgency(Economy())
    agency.book("transport", 1)
    agency.book("hotel", 1)
    print("total economy :", agency.booking.total())
    try:
        agency.book("hotel", 1)
    except ValueError as e:
        print("refuse :", e)
    agency.cancel_last()
    print("apres annulation :", agency.booking.total())
    agency.set_budget(Luxury())
    agency.book("hotel_abroad", 5)
    print("hotel a l'etranger (luxury, en DA) :", agency.booking.items[-1][2])


if __name__ == "__main__":
    main()
