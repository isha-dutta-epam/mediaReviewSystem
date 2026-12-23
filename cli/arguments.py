import argparse


def create_parser():

    parser = argparse.ArgumentParser(
        description="CLI-based Media Review System"
    )

    # Authentication
    parser.add_argument(
        "--register",
        nargs=2,
        metavar=("USERNAME", "PASSWORD"),
        help="Register a new user"
    )

    parser.add_argument(
        "--login",
        nargs=2,
        metavar=("USERNAME", "PASSWORD"),
        help="Login and generate JWT token"
    )

    parser.add_argument(
        "--token",
        type=str,
        help="JWT authentication token"
    )

    # Media commands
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

    # Review commands
    parser.add_argument(
        "--review",
        nargs=3,
        metavar=("MEDIA_ID", "RATING", "COMMENT"),
        help="Submit review using JWT authentication"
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

    parser.add_argument(
        "--bulk-review",
        type=str,
        metavar="FILE_NAME",
        help="Submit multiple reviews from CSV"
    )

    parser.add_argument(
        "--notification",
        type=int,
        metavar="MEDIA_ID",
        help="Get notifications for a media item"
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of worker threads"
    )

    return parser