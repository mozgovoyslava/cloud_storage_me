DC = docker compose
EXEC = docker exec -it
LOGS = docker logs
APP_FILE = docker_compose/app.yaml
APP_CONTAINER = main-app
ENV = --env-file .env
COMPOSE = $(DC) $(ENV) -f $(APP_FILE)


.PHONY: app
app:
	$(COMPOSE) up --build -d main-app

.PHONY: app-down
app-down:
	$(COMPOSE) rm --stop --force main-app

.PHONY: app-logs
app-logs:
	$(LOGS) $(APP_CONTAINER) -f

.PHONY: app-shell
app-shell:
	$(EXEC) $(APP_CONTAINER) bash
