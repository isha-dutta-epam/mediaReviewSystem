
from database.connection import init_db
from cli.arguments import create_parser
from cli.commands import run_command


def main():

    # Initialize database
    init_db()

    # Create argument parser
    parser = create_parser()

    # Read command-line arguments
    args = parser.parse_args()

    # Execute command
    run_command(args)


if __name__ == "__main__":
    main()
