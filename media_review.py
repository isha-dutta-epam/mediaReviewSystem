from database.connection import init_db
from cli.arguments import create_parser
from cli.commands import run_command


def main():

    # Create argument parser
    parser = create_parser()

    # Read command-line arguments
    args = parser.parse_args()

    # Initialize database only when required
    if not args.logout:
        init_db()

    # Execute command
    run_command(args)


if __name__ == "__main__":
    main()