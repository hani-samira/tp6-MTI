"""TP6 - Partie 1: ADAPTER (livre p.83).

Q1) Analyse du pattern et avantages
-----------------------------------
Probleme : le client attend l'interface `personne` (un seul champ `nom`), mais on possede
des objets `Person` (nom + prenom) qu'on ne veut / ne peut pas modifier.
Solution  : `adapter` herite de l'interface cible (`personne`) et CONVERTIT l'objet adapte
(`Person`) pour qu'il ressemble a la cible : nom = nom + "-" + prenom.

Avantages :
  - on reutilise une classe existante sans la modifier (OCP),
  - la conversion est isolee dans UNE classe (SRP),
  - le client ne connait que l'interface cible (DIP),
  - on peut brancher des classes de bibliotheques tierces / anciennes (legacy).
Inconvenient : une classe de plus, et un niveau d'indirection.

Q2) Adapters de dates : la machine stocke YYYY/MM/DD, on veut afficher
    MM/DD/YYYY et DD/MM/YYYY (et YYYY/DD/MM pour le troisieme style de l'enonce).

Lancer :  py workshop6/part1_adapter.py
"""
from abc import ABC, abstractmethod


# ----------------------------------------------------------------------
# Exemple du livre
# ----------------------------------------------------------------------
class Person:                                   # classe ADAPTEE
    def __init__(self, nom, prenom):
        self.nom = nom
        self.prenom = prenom


class personne:                                 # interface CIBLE attendue par le client
    def __init__(self, nomcomplet):
        self.nom = nomcomplet


class adapter(personne):                        # ADAPTER
    def __init__(self, person):
        self.nom = person.nom + "-" + person.prenom


# ----------------------------------------------------------------------
# Q2 : date stockee en YYYY/MM/DD
# ----------------------------------------------------------------------
class MachineDate:
    """ADAPTEE : la date telle que la machine la stocke (YYYY/MM/DD)."""

    def __init__(self, year, month, day):
        self.year, self.month, self.day = year, month, day

    def stored(self):
        return f"{self.year:04d}/{self.month:02d}/{self.day:02d}"


class DateDisplay(ABC):
    """CIBLE : ce que le client veut appeler, quel que soit le style."""

    def __init__(self, machine_date):
        self.date = machine_date

    @abstractmethod
    def display(self):
        pass


class USDateAdapter(DateDisplay):               # MM/DD/YYYY
    def display(self):
        d = self.date
        return f"{d.month:02d}/{d.day:02d}/{d.year:04d}"


class EuropeanDateAdapter(DateDisplay):         # DD/MM/YYYY
    def display(self):
        d = self.date
        return f"{d.day:02d}/{d.month:02d}/{d.year:04d}"


class YearDayMonthAdapter(DateDisplay):         # YYYY/DD/MM
    def display(self):
        d = self.date
        return f"{d.year:04d}/{d.day:02d}/{d.month:02d}"


def parse_stored(text):
    """Construit une MachineDate depuis la chaine 'YYYY/MM/DD'."""
    y, m, d = (int(p) for p in text.split("/"))
    return MachineDate(y, m, d)


def main():
    per = adapter(Person("Akli", "Mohand"))
    print(per.nom)                                   # Akli-Mohand

    date = parse_stored("2026/11/17")
    print("stockee      :", date.stored())
    for adapter_cls in (USDateAdapter, EuropeanDateAdapter, YearDayMonthAdapter):
        print(f"{adapter_cls.__name__:22}:", adapter_cls(date).display())


if __name__ == "__main__":
    main()
