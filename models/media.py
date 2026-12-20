
from abc import ABC, abstractmethod


class Media(ABC):

    def __init__(self, media_id, title, genre):
        self.media_id = media_id
        self.title = title
        self.genre = genre

    @abstractmethod
    def get_details(self):
        pass


class Movie(Media):

    def get_details(self):
        return (
            f"[Movie] ID: {self.media_id} | "
            f"Title: {self.title} | Genre: {self.genre}"
        )


class WebShow(Media):

    def get_details(self):
        return (
            f"[Web Show] ID: {self.media_id} | "
            f"Title: {self.title} | Genre: {self.genre}"
        )


class Song(Media):

    def get_details(self):
        return (
            f"[Song] ID: {self.media_id} | "
            f"Title: {self.title} | Genre: {self.genre}"
        )
