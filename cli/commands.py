
from services.media_service import (
    add_media,
    list_media,
    search_media,
    get_top_rated
)

from services.favorite_service import (
    add_user_favorite,
    remove_user_favorite,
    show_user_favorites
)

from services.recommendation_service import RecommendationService
from services.notification_service import NotificationService

from services.review_service import (
    submit_review,
    get_media_reviews,
    submit_bulk_reviews,
    edit_user_review,
    delete_user_review
)
from services.user_service import (
    register_user,
    login_user,
    logout_user
)

from auth.jwt_handler import verify_token
from auth.session import get_token
from utils.logger import logger


def get_authenticated_user(token=None):

    token = token or get_token()

    if not token:
        raise ValueError(
            "Authentication required. Please login first using --login."
        )

    payload = verify_token(token)

    return payload["user_id"]


def run_command(args):

    # ---------------- REGISTER ----------------

    if args.register:

        username, password = args.register

        try:
            user_id = register_user(username, password)

            print("[SUCCESS] Registration successful!")
            print(f"User ID: {user_id}")
            print(f"Username: {username}")

            logger.info("User registered | username=%s", username)

        except ValueError as error:
            print(f"[ERROR] {error}")
            logger.warning("Registration failed | error=%s", error)

    # ---------------- LOGIN ----------------

    elif args.login:

        username, password = args.login

        try:
            login_user(username, password)

            print("\n[SUCCESS] Login successful!")
            print("Your session has been saved.")
            

            logger.info("User login successful | username=%s", username)

        except ValueError as error:
            print(f"[ERROR] {error}")
            logger.warning("Login failed | username=%s", username)

    # ---------------- LOGOUT ----------------

    elif args.logout:

        try:
            logout_user()

            print("[SUCCESS] Logged out successfully.")
            logger.info("User logged out")

        except ValueError as error:
            print(f"[WARNING] {error}")
            logger.warning("Logout failed | error=%s", error)

    # ---------------- ADD MEDIA ----------------

    elif args.add_media:

        try:
            user_id = get_authenticated_user(args.token)

            title, media_type, genre = args.add_media

            media = add_media(
                title=title,
                media_type=media_type,
                genre=genre
            )

            print("\n[SUCCESS] Media added successfully!")
            print(media.get_details())

            logger.info(
                "Media added | user_id=%s | media_id=%s",
                user_id, media.media_id
            )

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- LIST MEDIA ----------------

    elif args.list:

        media_list = list_media()

        if not media_list:
            print("No media found.")
            return

        print("\n--- Media Catalog ---")

        for media in media_list:
            print(media.get_details())

    # ---------------- SEARCH MEDIA ----------------

    elif args.search:

        results = search_media(args.search)

        if not results:
            print(f"No media found matching '{args.search}'.")
            return

        print(f"\n--- Search Results for '{args.search}' ---")

        for media in results:
            print(media.get_details())

    # ---------------- TOP RATED ----------------

    elif args.top_rated:

        results = get_top_rated()

        print("\n--- Top-Rated Media ---")

        for media, avg_rating in results:
            print(
                f"{media.get_details()} | "
                f"Avg Rating: {avg_rating:.1f} ⭐"
            )

    # ---------------- SUBMIT REVIEW ----------------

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

    # ---------------- EDIT REVIEW ----------------

    elif args.edit_review:

        try:
            user_id = get_authenticated_user(args.token)

            review_id = int(args.edit_review[0])
            rating = int(args.edit_review[1])
            comment = args.edit_review[2]

            edit_user_review(
                review_id,
                user_id,
                rating,
                comment
            )

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- DELETE REVIEW ----------------

    elif args.delete_review is not None:

        try:
            user_id = get_authenticated_user(args.token)

            delete_user_review(
                args.delete_review,
                user_id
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

    elif args.recommend:

        try:
            user_id = get_authenticated_user(args.token)

            service = RecommendationService()

            recommendations = service.get_recommendations_for_user(
                user_id=user_id,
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

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- ADD FAVORITE ----------------

    elif args.favorite is not None:

        try:
            user_id = get_authenticated_user(args.token)
            add_user_favorite(user_id, args.favorite)

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- REMOVE FAVORITE ----------------

    elif args.unfavorite is not None:

        try:
            user_id = get_authenticated_user(args.token)
            remove_user_favorite(user_id, args.unfavorite)

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- VIEW FAVORITES ----------------

    elif args.my_favorites:

        try:
            user_id = get_authenticated_user(args.token)
            show_user_favorites(user_id)

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    # ---------------- NOTIFICATIONS ----------------

    elif args.notification:

        try:
            user_id = get_authenticated_user(args.token)

            service = NotificationService()
            service.get_notifications(user_id)

        except (ValueError, KeyError) as error:
            print(f"[ERROR] {error}")

    else:
        print("Please provide a valid command.")
