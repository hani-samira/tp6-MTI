"""TP6 - Partie 2: FACADE (livre p.84-85).

Exemple du livre : une facade (guichet) qui cache 3 sous-systemes (CCP, eau, electricite/gaz).

Q1) Ressources d'information pour les etudiants : site du departement, plateforme e-learning
    du departement, plateforme e-learning de l'universite, pages Facebook (departement,
    faculte, universite), groupes d'etudiants. -> UNE facade `StudentPortal` qui les regroupe.

Q2) Algerie Poste : deux strategies de guichets, critique dans CRITIQUE ci-dessous.
    Ici on les implemente aussi (Facade = guichet unique / sous-systemes = guichets specialises).

Lancer :  py workshop6/part2_facade.py
"""


# ----------------------------------------------------------------------
# Exemple du livre
# ----------------------------------------------------------------------
class Subsystem1:
    def operation1(self):
        print("operation retrait ccp")

    def operation2(self):
        print("operation virement ccp")


class Subsystem2:
    def operation1(self):
        print("operation paiement facture de l'eau ADE")


class Subsystem3:
    def operation1(self):
        print("operation paiement facture electricite/gaz Sonelgaz")


class Facade:
    """Sait quelle classe du sous-systeme traite quelle demande et lui delegue."""

    def __init__(self):
        self._subsystem_1 = Subsystem1()
        self._subsystem_2 = Subsystem2()
        self._subsystem_3 = Subsystem3()

    def operation_retrait_ccp(self):
        self._subsystem_1.operation1()

    def operation_virement_ccp(self):
        self._subsystem_1.operation2()

    def operation_fact_eau(self):
        self._subsystem_2.operation1()

    def operation_fact_elec_gaz(self):
        self._subsystem_3.operation1()


# ----------------------------------------------------------------------
# Q1 : portail d'information des etudiants
# ----------------------------------------------------------------------
class DepartmentSite:
    def news(self):
        return "[Site departement] emploi du temps, annonces, resultats"


class DepartmentElearning:
    def news(self):
        return "[E-learning departement] cours, TD/TP, devoirs"


class UniversityElearning:
    def news(self):
        return "[E-learning universite] plateforme generale, inscriptions pedagogiques"


class FacebookPages:
    def __init__(self, pages=("departement", "faculte", "universite")):
        self.pages = pages

    def news(self):
        return "[Facebook] pages : " + ", ".join(self.pages)


class StudentGroups:
    def news(self):
        return "[Groupes etudiants] entraide, partage de documents"


class StudentPortal:
    """FACADE : un seul point d'acces pour tout l'etudiant."""

    def __init__(self):
        self._sources = {
            "site": DepartmentSite(),
            "elearning_dept": DepartmentElearning(),
            "elearning_univ": UniversityElearning(),
            "facebook": FacebookPages(),
            "groups": StudentGroups(),
        }

    def show_all(self):
        """Regroupe tous les affichages au meme endroit."""
        return [src.news() for src in self._sources.values()]

    def show(self, name):
        return self._sources[name].news()


# ----------------------------------------------------------------------
# Q2 : Algerie Poste, guichet unique vs guichets specialises
# ----------------------------------------------------------------------
OPERATIONS = {"retrait": 2, "virement": 3, "facture": 4, "courrier": 1}   # duree en minutes


class SpecializedCounter:
    """Guichet specialise : ne traite qu'UNE operation."""

    def __init__(self, operation):
        self.operation = operation
        self.served = 0

    def serve(self, operation):
        if operation != self.operation:
            raise ValueError(f"guichet {self.operation}: refuse {operation}")
        self.served += 1
        return OPERATIONS[operation]


class UniqueCounter:
    """Guichet unique (Facade) : accepte toutes les operations et delegue."""

    def __init__(self):
        self.counters = {op: SpecializedCounter(op) for op in OPERATIONS}

    def serve(self, operation):
        return self.counters[operation].serve(operation)


def simulate(queue, counters_count, specialized):
    """Temps total d'attente simule pour une file de clients (operations).

    - guichet unique : n guichets polyvalents, le client prend le premier libre.
    - guichets specialises : chaque operation a SA file -> le temps = max des files.
    """
    if specialized:
        per_counter = {op: 0 for op in OPERATIONS}
        for op in queue:
            per_counter[op] += OPERATIONS[op]
        return max(per_counter.values())
    free_at = [0] * counters_count
    for op in queue:
        i = free_at.index(min(free_at))
        free_at[i] += OPERATIONS[op]
    return max(free_at)


CRITIQUE = """
Guichet unique (tout par un seul guichet)
  + simple pour le client (il n'a pas a savoir ou aller), personnel polyvalent, charge repartie.
  - formation longue et couteuse, un client avec une operation longue bloque tous les autres,
    risque d'erreurs (trop de procedures a connaitre), file unique tres longue aux heures de pointe.
Guichets specialises (un guichet par operation)
  + agents experts donc rapides et fiables, securite (separation des taches).
  - le client doit trouver le bon guichet (parfois plusieurs files), guichets inegalement
    charges (l'un deborde, l'autre est vide), fragile si l'agent est absent.
Compromis recommande : une FACADE (accueil unique) devant des guichets specialises
  = le client ne voit qu'un point d'entree, le travail reste reparti entre experts.
"""


def main():
    portal = StudentPortal()
    print("\n".join(portal.show_all()))
    print()
    f = Facade()
    f.operation_retrait_ccp()
    f.operation_virement_ccp()
    f.operation_fact_eau()
    f.operation_fact_elec_gaz()
    print()
    queue = ["retrait", "facture", "facture", "virement", "courrier", "retrait", "facture"]
    print("temps guichet unique (2 guichets) :", simulate(queue, 2, specialized=False), "min")
    print("temps guichets specialises        :", simulate(queue, 2, specialized=True), "min")
    print(CRITIQUE)


if __name__ == "__main__":
    main()
