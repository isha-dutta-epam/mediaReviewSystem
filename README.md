Environment & Git
python --version
pytest --version
git status
git branch
git log --oneline -5


Database & media
python media_review.py --list
python media_review.py --search Inception
python media_review.py --top-rated


Authentication
python media_review.py --register USERNAME PASSWORD
python media_review.py --login USERNAME PASSWORD
python media_review.py --logout

==============
python media_review.py --login isha123 Isha@123

python media_review.py --login abhi abhi@1234
==============

Review operations
python media_review.py --review 1 5 "Great movie"                   # MediaId Rating "Comment"
python media_review.py --reviews 1                                  # MediaId
python media_review.py --edit-review 77 3 "Updated review"          # ReviewId NewRating "Updated Comment"
python media_review.py --delete-review 78                           # ReviewId


Bulk review & recommendations
python media_review.py --bulk-review FILE_NAME --workers 4
python media_review.py --recommend      


Favorites & notifications
python media_review.py --favorite 1                                 # MediaId
python media_review.py --my-favorites
python media_review.py --unfavorite 1

python media_review.py --notification


Redis
docker ps
docker start media-review-redis
python media_review.py --reviews 1      # MediaId


Pytest
python -m pytest tests/ -v