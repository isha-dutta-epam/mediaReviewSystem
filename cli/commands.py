
from services.media_service import (
    list_media,
    search_media,
    get_top_rated
)


def run_command(args):

    if args.list:

        media_list = list_media()

        if not media_list:
            print("No media found.")
            return

        print("\n--- Media Catalog ---")

        for media in media_list:
            print(media.get_details())

        print("-" * 23)

    elif args.search:

        results = search_media(args.search)

        if not results:
            print(f"No media found matching '{args.search}'.")
            return

        print(f"\n--- Search Results for '{args.search}' ---")

        for media in results:
            print(media.get_details())

        print("-" * (24 + len(args.search)))

    elif args.top_rated:

        results = get_top_rated()

        print("\n--- Top-Rated Media ---")

        for media, avg_rating in results:
            print(
                f"{media.get_details()} | "
                f"Avg Rating: {avg_rating:.1f} ⭐"
            )

        print("-" * 25)

    else:
        print("Please provide a valid command.")
