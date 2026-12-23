from services.media_service import (
    list_media,
    search_media,
    get_top_rated
)

from services.recommendation_service import RecommendationService
from services.notification_service import NotificationService

from services.review_service import (
    submit_review,
    get_media_reviews,
    submit_bulk_reviews
)

from services.user_service import (
    register_user,
    login_user
)

from auth.jwt_handler import verify_token


def get_authenticated_user(token):

    if not token:
        raise ValueError("Authentication required. Please provide --token.")

    payload = verify_token(token)

    return payload["user_id"]


def run_command(args):

    # ---------------- AUTHENTICATION ----------------

    if args.register:

        username, password = args.register

        try:

            user_id = register_user(username, password)

            print("[SUCCESS] Registration successful!")
            print(f"User ID: {user_id}")
            print(f"Username: {username}")

        except ValueError as error:
            print(f"[ERROR] {error}")

    elif args.login:

        username, password = args.login

        try:

            token = login_user(username, password)

            print("\n[SUCCESS] Login successful!")
            print("\nYour JWT Token:")
            print(token)
            print("\nKeep this token private.")

        except ValueError as error:
            print(f"[ERROR] {error}")

    # ---------------- MEDIA ----------------

    elif args.list:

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

    elif args.top_rated:

        results = get_top_rated()

        print("\n--- Top-Rated Media ---")

        for media, avg_rating in results:
            print(
                f"{media.get_details()} | "
                f"Avg Rating: {avg_rating:.1f} ⭐"
            )

    # ---------------- REVIEW ----------------

    elif args.review:

        try:

            user_id = get_authenticated_user(args.token)

            media_id = int(args.review[0])
            rating = int(args.review[1])
            comment = args.review[2]

            review = submit_review(
                media_id,
                user_id,
                rating,
                comment
            )

            print("\n[INFO] Review submitted successfully!")
            print(review.get_details())

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- BULK REVIEW ----------------

    elif args.bulk_review:

        try:

            user_id = get_authenticated_user(args.token)

            submit_bulk_reviews(
                file_name=args.bulk_review,
                user_id=user_id,
                max_workers=args.workers
            )

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- VIEW REVIEWS ----------------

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

    # ---------------- RECOMMENDATIONS ----------------

    elif args.recommend is not None:

        service = RecommendationService()

        recommendations = service.get_recommendations_for_user(
            user_id=args.recommend,
            limit=5
        )

        print("\n--- Personalized Recommendations ---")

        if not recommendations:
            print("No personalized recommendations found.")

        else:

            for item in recommendations:

                print(
                    f"ID: {item['media_id']} | "
                    f"Title: {item['title']} | "
                    f"Genre: {item['genre']} | "
                    f"Average: {item['average_rating']}/5 | "
                    f"Reviews: {item['review_count']}"
                )

    # ---------------- NOTIFICATIONS ----------------

    elif args.notification:

        service = NotificationService()

        service.get_notifications(args.notification)

    else:

        print("Please provide a valid command.")