"""TP6 - Partie 4: STRATEGY (livre p.88).

Une famille d'algorithmes, chacun encapsule, interchangeables : le Context ne connait que
l'interface Strategy.

Q1) Passage entre les annees d'etude en licence et en master (moyenne, credits necessaires,
    unites obligatoires).
Q2) Credit bancaire avec ou sans interets (credit classique / credit islamique sans riba).

Lancer :  py workshop6/part4_strategy.py
"""
from abc import ABC, abstractmethod


# ----------------------------------------------------------------------
# Exemple du livre
# ----------------------------------------------------------------------
class Context:
    def __init__(self, strategy):
        self._strategy = strategy

    def context_interface(self):
        return self._strategy.algorithm_interface()


class Strategy(ABC):
    @abstractmethod
    def algorithm_interface(self):
        pass


class ConcreteStrategyA(Strategy):
    def algorithm_interface(self):
        return "A"


class ConcreteStrategyB(Strategy):
    def algorithm_interface(self):
        return "B"


# ----------------------------------------------------------------------
# Q1 : passage d'une annee a l'autre
# ----------------------------------------------------------------------
class Student:
    def __init__(self, name, average, credits, units_validated=()):
        self.name = name
        self.average = average              # moyenne annuelle /20
        self.credits = credits              # credits obtenus dans l'annee
        self.units_validated = set(units_validated)


class PromotionStrategy(ABC):
    @abstractmethod
    def can_pass(self, student):
        pass


class LicencePromotion(PromotionStrategy):
    """Licence : moyenne >= 10 (passage direct) OU au moins 30 credits sur 60 (par dettes)."""
    MIN_AVERAGE, MIN_CREDITS = 10.0, 30

    def can_pass(self, student):
        return student.average >= self.MIN_AVERAGE or student.credits >= self.MIN_CREDITS


class MasterPromotion(PromotionStrategy):
    """Master : moyenne >= 10 ET 45 credits au moins ET toutes les unites fondamentales."""
    MIN_AVERAGE, MIN_CREDITS = 10.0, 45
    REQUIRED_UNITS = {"UEF1", "UEF2"}

    def can_pass(self, student):
        return (student.average >= self.MIN_AVERAGE
                and student.credits >= self.MIN_CREDITS
                and self.REQUIRED_UNITS <= student.units_validated)


class Cursus(Context):
    """Context : le cursus utilise la strategie de passage de son niveau."""

    def __init__(self, level, strategy):
        super().__init__(strategy)
        self.level = level

    def decide(self, student):
        ok = self._strategy.can_pass(student)
        return f"{student.name} ({self.level}): {'ADMIS' if ok else 'AJOURNE'}"


# ----------------------------------------------------------------------
# Q2 : credit bancaire
# ----------------------------------------------------------------------
class CreditStrategy(ABC):
    @abstractmethod
    def total_to_repay(self, amount, months):
        pass


class InterestCredit(CreditStrategy):
    """Credit avec interets : montant * (1 + taux annuel * annees)."""

    def __init__(self, annual_rate=0.05):
        self.annual_rate = annual_rate

    def total_to_repay(self, amount, months):
        return round(amount * (1 + self.annual_rate * months / 12), 2)


class InterestFreeCredit(CreditStrategy):
    """Credit sans interets : on rembourse seulement le montant emprunte."""

    def total_to_repay(self, amount, months):
        return float(amount)


class BankLoan(Context):
    def __init__(self, amount, months, strategy):
        super().__init__(strategy)
        self.amount, self.months = amount, months

    def set_strategy(self, strategy):           # on peut changer d'algorithme a l'execution
        self._strategy = strategy

    def monthly_payment(self):
        return round(self._strategy.total_to_repay(self.amount, self.months) / self.months, 2)


def main():
    print(Context(ConcreteStrategyA()).context_interface(),
          Context(ConcreteStrategyB()).context_interface())

    s1, s2 = Student("Karim", 11.2, 60), Student("Nadia", 9.1, 36, {"UEF1"})
    licence, master = Cursus("Licence", LicencePromotion()), Cursus("Master", MasterPromotion())
    print(licence.decide(s1), "|", licence.decide(s2))
    print(master.decide(s1), "|", master.decide(Student("Nadia", 12, 50, {"UEF1", "UEF2"})))

    loan = BankLoan(120000, 24, InterestCredit(0.06))
    print("avec interets :", loan.monthly_payment(), "DA / mois")
    loan.set_strategy(InterestFreeCredit())
    print("sans interets :", loan.monthly_payment(), "DA / mois")


if __name__ == "__main__":
    main()
