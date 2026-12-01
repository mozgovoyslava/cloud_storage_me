DC = docker compose
EXEC = docker exec -it
LOGS = docker logs
APP_FILE = docker_compose/app.yaml
STORAGES_FILE = docker_compose/storages.yaml
APP_CONTAINER = main-app
ENV = --env-file .env
COMPOSE = $(DC) $(ENV) -f $(APP_FILE)


.PHONY: app
app:
	$(COMPOSE) up --build -d $(APP_CONTAINER)

.PHONY: app-down
app-down:
	$(COMPOSE) rm --stop --force $(APP_CONTAINER)

.PHONY: app-logs
app-logs:
	$(LOGS) -f $(APP_CONTAINER)

.PHONY: app-shell
app-shell:
	$(EXEC) $(APP_CONTAINER) bash


.PHONY: storages
storages:
	$(DC) $(ENV) -f $(STORAGES_FILE) up -d postgres

.PHONY: storages-down
storages-down:
	$(DC) $(ENV) -f $(STORAGES_FILE) rm --stop --force postgres


.PHONY: all
all:
	$(COMPOSE) -f $(STORAGES_FILE) up --build -d

.PHONY: down
down:
	$(COMPOSE) -f $(STORAGES_FILE) down