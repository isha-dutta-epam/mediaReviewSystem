class User:

    def __init__(self, user_id, username):

        self.user_id = user_id
        self.username = username

    def get_details(self):

        return (
            f"User ID: {self.user_id} | "
            f"Username: {self.username}"
        )