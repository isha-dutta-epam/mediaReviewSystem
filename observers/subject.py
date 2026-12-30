
class ReviewSubject:

    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def detach(self, observer):
        self.observers.remove(observer)

    def notify(self, review, action="added"):

        for observer in self.observers:
            observer.update(review, action=action)