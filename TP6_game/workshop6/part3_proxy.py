"""TP6 - Partie 3: PROXY (livre p.86-87).

Le Proxy a la MEME interface que le sujet reel : il controle l'acces (verification, cache,
journal, chargement paresseux...) puis delegue au sujet reel.

Note : l'exemple du livre contient une erreur (`Proxy.__init__(self, RealSubject)` mais
utilise `real_subject`). Ici le parametre s'appelle `real_subject`.

Q1) Salle de sport / stade : proxy qui verifie le pass sanitaire (covid19) avant d'entrer.
Q2) Depot de dossier de visa : l'ambassade sous-traite a une societe specialisee ->
    le proxy (societe) verifie le dossier, encaisse, journalise, puis transmet a l'ambassade.

Lancer :  py workshop6/part3_proxy.py
"""
from abc import ABC, abstractmethod


# ----------------------------------------------------------------------
# Exemple du livre
# ----------------------------------------------------------------------
class RealSubject:
    def request(self):
        print("RealSubject: Handling request.")


class Proxy(RealSubject):
    def __init__(self, real_subject):
        self._real_subject = real_subject

    def request(self):
        if self.check_access():
            self._real_subject.request()
            self.log_access()

    def check_access(self):
        print("Proxy: Checking access prior to firing a real request.")
        return True

    def log_access(self):
        print("Proxy: Logging the time of request.")


def client_code(subject: RealSubject):
    subject.request()


# ----------------------------------------------------------------------
# Q1 : pass sanitaire
# ----------------------------------------------------------------------
class Visitor:
    def __init__(self, name, vaccinated=False, negative_test=False):
        self.name = name
        self.vaccinated = vaccinated
        self.negative_test = negative_test

    @property
    def health_pass(self):
        return self.vaccinated or self.negative_test


class Place(ABC):
    """Interface commune au lieu reel et au proxy."""

    @abstractmethod
    def enter(self, visitor):
        pass


class Stadium(Place):                           # sujet reel
    def __init__(self):
        self.inside = []

    def enter(self, visitor):
        self.inside.append(visitor.name)
        return f"{visitor.name} est entre dans le stade"


class HealthPassProxy(Place):                   # proxy de protection
    def __init__(self, place):
        self._place = place
        self.log = []

    def enter(self, visitor):
        if not visitor.health_pass:
            self.log.append((visitor.name, "REFUSE"))
            return f"{visitor.name}: acces refuse (pas de pass sanitaire)"
        self.log.append((visitor.name, "ADMIS"))
        return self._place.enter(visitor)


# ----------------------------------------------------------------------
# Q2 : depot de visa
# ----------------------------------------------------------------------
class VisaApplication:
    REQUIRED = ("passport", "photo", "bank_statement", "invitation")

    def __init__(self, applicant, documents=()):
        self.applicant = applicant
        self.documents = set(documents)

    def missing(self):
        return [d for d in self.REQUIRED if d not in self.documents]


class VisaService(ABC):
    @abstractmethod
    def submit(self, application):
        pass


class Embassy(VisaService):                     # sujet reel
    def submit(self, application):
        return f"Ambassade: dossier de {application.applicant} traite"


class VisaCompanyProxy(VisaService):            # proxy = societe specialisee
    FEE = 3000

    def __init__(self, embassy):
        self._embassy = embassy
        self.cash = 0
        self.received = []

    def submit(self, application):
        missing = application.missing()
        if missing:                                         # 1) controle
            return f"Societe: dossier incomplet, manque {', '.join(missing)}"
        self.cash += self.FEE                               # 2) frais de service
        self.received.append(application.applicant)         # 3) journal
        return self._embassy.submit(application)            # 4) delegation


def main():
    print("--- exemple du livre ---")
    real = RealSubject()
    client_code(real)
    client_code(Proxy(real))

    print("--- pass sanitaire ---")
    gate = HealthPassProxy(Stadium())
    for v in (Visitor("Amine", vaccinated=True), Visitor("Sara"), Visitor("Yacine", negative_test=True)):
        print(gate.enter(v))

    print("--- visa ---")
    company = VisaCompanyProxy(Embassy())
    print(company.submit(VisaApplication("Lina", ("passport", "photo"))))
    print(company.submit(VisaApplication("Lina", VisaApplication.REQUIRED)))


if __name__ == "__main__":
    main()
