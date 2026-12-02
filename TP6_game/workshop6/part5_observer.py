"""TP6 - Partie 5: OBSERVER (livre p.89-90).

Dependance 1-a-plusieurs : quand le Subject change d'etat, tous ses Observers sont prevenus
automatiquement (il ne connait que l'interface Observer).

Q1) Notifications du site du departement : l'etudiant s'inscrit pour recevoir les nouvelles
    publications.
Q2) Calendrier : les utilisateurs s'inscrivent pour recevoir des rappels.

Lancer :  py workshop6/part5_observer.py
"""


# ----------------------------------------------------------------------
# Exemple du livre
# ----------------------------------------------------------------------
class Subject:
    def __init__(self):
        self._observers = []                 # liste (ordre d'inscription conserve)
        self._subject_state = None

    def attach(self, observer):
        observer._subject = self
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        observer._subject = None
        if observer in self._observers:
            self._observers.remove(observer)

    def _notify(self):
        for observer in list(self._observers):
            observer.update(self._subject_state)

    def subject_state(self, arg):
        self._subject_state = arg
        self._notify()


class Observer:
    def __init__(self):
        self._subject = None
        self._observer_state = None

    def update(self, arg):
        pass

    def show(self):
        print(self._observer_state)


class ConcreteObserver(Observer):
    def update(self, arg):
        self._observer_state = arg


# ----------------------------------------------------------------------
# Q1 : site du departement
# ----------------------------------------------------------------------
class DepartmentSite(Subject):
    """Subject : publie de nouveaux posts."""

    def __init__(self):
        super().__init__()
        self.posts = []

    def publish(self, title):
        self.posts.append(title)
        self.subject_state(title)            # notifie tous les inscrits


class StudentObserver(Observer):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.inbox = []

    def update(self, arg):
        self._observer_state = arg
        self.inbox.append(f"[{self.name}] nouveau post : {arg}")


# ----------------------------------------------------------------------
# Q2 : calendrier avec rappels
# ----------------------------------------------------------------------
class Calendar(Subject):
    def __init__(self):
        super().__init__()
        self.events = {}                     # date -> titre

    def add_event(self, date, title):
        self.events[date] = title

    def tick(self, today):
        """Appele chaque jour : previent les inscrits si un evenement a lieu aujourd'hui."""
        if today in self.events:
            self.subject_state((today, self.events[today]))


class User(Observer):
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.reminders = []

    def update(self, arg):
        date, title = arg
        self._observer_state = arg
        self.reminders.append(f"[{self.name}] rappel {date} : {title}")


def main():
    subject = Subject()
    ahmed, salem = ConcreteObserver(), ConcreteObserver()
    subject.attach(ahmed)
    subject.attach(salem)
    subject.subject_state(123)
    ahmed.show()
    salem.show()
    subject.subject_state(99)
    ahmed.show()
    salem.show()

    print("--- site du departement ---")
    site, a, b = DepartmentSite(), StudentObserver("Ali"), StudentObserver("Meriem")
    site.attach(a)
    site.attach(b)
    site.publish("Resultats du TP5")
    site.detach(b)                           # Meriem se desinscrit
    site.publish("TP6 disponible")
    print("\n".join(a.inbox + b.inbox))

    print("--- calendrier ---")
    cal, u = Calendar(), User("Yasmine")
    cal.add_event("2026-12-01", "Examen MTI")
    cal.attach(u)
    cal.tick("2026-11-30")
    cal.tick("2026-12-01")
    print("\n".join(u.reminders))


if __name__ == "__main__":
    main()
