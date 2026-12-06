.PHONY: dev
dev:
	bin/flask --app app run --debug

prod:
	bin/gunicorn -c gunicorn_config.py production:app

test:
	TESTING=true bin/pytest tests
