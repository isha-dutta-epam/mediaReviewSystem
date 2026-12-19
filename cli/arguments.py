
import argparse


def create_parser():

    parser = argparse.ArgumentParser(
        description="CLI-based Media Review System"
    )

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

    return parser
