
import logging

from observers.observer import Observer


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class LoggingObserver(Observer):

    def update(self, event, data):

        logging.info(
            "Event: %s | Review data: %s",
            event,
            data
        )
