VENV = venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip
MANAGE = $(PYTHON) manage.py

# Create virtual environment and install dependencies
venv:
	python3.12 -m venv $(VENV)
	$(PIP) install -r requirements.txt

# Install dependencies into existing venv
install:
	$(PIP) install -r requirements.txt

# Run database migrations
migrate:
	$(MANAGE) migrate

# Create new migration files
makemigrations:
	$(MANAGE) makemigrations

# Run the development server
run:
	$(MANAGE) runserver

# Run the development server on a custom port (usage: make run-port PORT=8080)
run-port:
	$(MANAGE) runserver 0.0.0.0:$(PORT)

# Create a superuser for the admin panel
superuser:
	$(MANAGE) createsuperuser

# Open Django shell
shell:
	$(MANAGE) shell

# Run tests
test:
	$(MANAGE) test

# Check for project issues
check:
	$(MANAGE) check

# Show all URL routes
urls:
	$(MANAGE) show_urls 2>/dev/null || echo "Install django-extensions for show_urls, or use: $(MANAGE) shell -c \"from django.urls import get_resolver; [print(p.pattern) for p in get_resolver().url_patterns]\""

# Collect static files
collectstatic:
	$(MANAGE) collectstatic --noinput

# Flush the database (destructive)
flush:
	$(MANAGE) flush

# Full setup: create venv, install deps, run migrations
setup: venv migrate

# Clean up pyc files and __pycache__ directories
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

# Remove virtual environment
clean-venv:
	rm -rf $(VENV)

# Full clean and rebuild
reset: clean-venv setup

.PHONY: install migrate makemigrations run run-port superuser shell test check urls collectstatic flush setup clean clean-venv reset
