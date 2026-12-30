.PHONY: migrate runserver daphne redis-up static

migrate:
	python3 manage.py migrate

runserver:
	DJANGO_DEBUG=1 python3 manage.py runserver 0.0.0.0:8000

daphne:
	DJANGO_DEBUG=1 ./start_local_daphne.sh

static:
	python3 manage.py collectstatic --noinput

redis-up:
	docker run -d --name redis-local -p 6379:6379 redis:7 || true
