
import argparse


def create_parser():

    parser = argparse.ArgumentParser(
        description="CLI-based Media Review System"
    )

    # Authentication
    parser.add_argument(
        "--register",
        nargs=2,
        metavar=("USERNAME", "PASSWORD")
    )

    parser.add_argument(
        "--login",
        nargs=2,
        metavar=("USERNAME", "PASSWORD")
    )

    parser.add_argument("--logout", action="store_true")
    parser.add_argument("--token", type=str)

    # Media
    parser.add_argument(
        "--add-media",
        nargs=3,
        metavar=("TITLE", "TYPE", "GENRE")
    )

    parser.add_argument("--list", action="store_true")
    parser.add_argument("--search", type=str)
    parser.add_argument("--top-rated", action="store_true")

    # Reviews
    parser.add_argument(
        "--review",
        nargs=3,
        metavar=("MEDIA_ID", "RATING", "COMMENT")
    )

    parser.add_argument(
        "--reviews",
        type=int,
        metavar="MEDIA_ID"
    )

    parser.add_argument(
        "--bulk-review",
        type=str,
        metavar="FILE_NAME"
    )

    parser.add_argument("--workers", type=int, default=4)

    # Edit review
    parser.add_argument(
        "--edit-review",
        nargs=3,
        metavar=("REVIEW_ID", "RATING", "COMMENT"),
        help="Edit your own review"
    )

    # Delete review
    parser.add_argument(
        "--delete-review",
        type=int,
        metavar="REVIEW_ID",
        help="Delete your own review"
    )

    # Recommendations
    parser.add_argument(
        "--recommend",
        action="store_true"
    )

    # Notifications
    parser.add_argument(
        "--notification",
        action="store_true"
    )

    # Favorites
    parser.add_argument(
        "--favorite",
        type=int,
        metavar="MEDIA_ID"
    )

    parser.add_argument(
        "--unfavorite",
        type=int,
        metavar="MEDIA_ID"
    )

    parser.add_argument(
        "--my-favorites",
        action="store_true"
    )

    return parser
