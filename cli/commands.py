
from services.media_service import (
    list_media,
    search_media,
    get_top_rated
)

from services.review_service import (
    submit_review,
    get_media_reviews
)


def run_command(args):

    # Day 1: List media
    if args.list:
        media_list = list_media()

        if not media_list:
            print("No media found.")
            return

        print("\n--- Media Catalog ---")

        for media in media_list:
            print(media.get_details())

        print("-" * 23)

    # Day 1: Search media
    elif args.search:
        results = search_media(args.search)

        if not results:
            print(f"No media found matching '{args.search}'.")
            return

        print(f"\n--- Search Results for '{args.search}' ---")

        for media in results:
            print(media.get_details())

        print("-" * (24 + len(args.search)))

    # Day 1: Top rated
    elif args.top_rated:
        results = get_top_rated()

        print("\n--- Top-Rated Media ---")

        for media, avg_rating in results:
            print(
                f"{media.get_details()} | "
                f"Avg Rating: {avg_rating:.1f} ⭐"
            )

        print("-" * 25)

    # Day 2: Submit review
    elif args.review:
        try:
            media_id = int(args.review[0])
            user_id = int(args.review[1])
            rating = int(args.review[2])
            comment = args.review[3]

            review = submit_review(
                media_id,
                user_id,
                rating,
                comment
            )

            print("\n[INFO] Review submitted successfully!")
            print(review.get_details())

        except ValueError as error:
            print(f"[ERROR] {error}")

    # Day 2: View reviews
    elif args.reviews is not None:
        try:
            reviews = get_media_reviews(args.reviews)

            if not reviews:
                print("No reviews found for this media.")
                return

            print("\n--- Media Reviews ---")

            for review in reviews:
                print(review.get_details())

        except ValueError as error:
            print(f"[ERROR] {error}")

    else:
        print("Please provide a valid command.")
