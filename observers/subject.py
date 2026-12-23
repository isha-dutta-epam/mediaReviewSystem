
# class Subject:

#     def __init__(self):
#         self._observers = []

#     def attach(self, observer):
#         if observer not in self._observers:
#             self._observers.append(observer)

#     def detach(self, observer):
#         if observer in self._observers:
#             self._observers.remove(observer)

#     def notify(self, event, data):

#         for observer in self._observers:
#             observer.update(event, data)
class ReviewSubject:

    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def detach(self, observer):
        self.observers.remove(observer)

    def notify(self, review):

        for observer in self.observers:
            observer.update(review)