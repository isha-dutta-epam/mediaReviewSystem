
import argparse


def create_parser():
    parser = argparse.ArgumentParser(
        description="CLI-based Media Review System"
    )

    # Day 1 commands
    parser.add_argument(
        "--list",
        action="store_true",
        help="View all media"
    )

    parser.add_argument(
        "--search",
        type=str,
        help="Search media by title"
    )

    parser.add_argument(
        "--top-rated",
        action="store_true",
        help="Get top-rated media"
    )

    # Day 2 commands
    parser.add_argument(
        "--review",
        nargs=4,
        metavar=("MEDIA_ID", "USER_ID", "RATING", "COMMENT"),
        help="Submit a review"
    )

    parser.add_argument(
        "--reviews",
        type=int,
        metavar="MEDIA_ID",
        help="View reviews for a media item"
    )
    parser.add_argument(
        "--recommend",
        type=int,
        metavar="USER_ID",
        help="Recommend media for user"
    )

    return parser
