PORT ?= 8000

install:
	uv sync
	npm install

build-css:
	npm run build:css

dev: build-css
	uv run flask --debug --app page_analyzer:app run

lint:
	uv run ruff check .

build:
	./build.sh

start: build-css
	uv run gunicorn -w 5 -b 0.0.0.0:$(PORT) page_analyzer:app

render-start:
	gunicorn -w 5 -b 0.0.0.0:$(PORT) page_analyzer:app
