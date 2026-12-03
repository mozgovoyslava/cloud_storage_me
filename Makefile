DC = docker compose
EXEC = docker exec -it
LOGS = docker logs
APP_FILE = docker_compose/app.yaml
STORAGES_FILE = docker_compose/storages.yaml
APP_CONTAINER = main-app
ENV = --env-file .env
COMPOSE = $(DC) $(ENV) -f $(APP_FILE)
COMPOSE_ALL = $(COMPOSE) -f $(STORAGES_FILE)

ALEMBIC = $(COMPOSE_ALL) run --rm --no-deps --build -T \
	--user "$$(id -u):$$(id -g)" \
	--volume "$(CURDIR)/alembic.ini:/alembic.ini:ro" \
	$(APP_CONTAINER) alembic -c /alembic.ini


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
	$(COMPOSE_ALL) up --build -d

.PHONY: down
down:
	$(COMPOSE_ALL) down


.PHONY: migrate
migrate:
	$(COMPOSE_ALL) up -d --wait postgres
	$(ALEMBIC) upgrade head

.PHONY: migration
migration:
	$(if $(strip $(m)),,$(error Укажи имя миграции через m))
	$(COMPOSE_ALL) up -d --wait postgres
	$(ALEMBIC) revision --autogenerate -m "$(m)"