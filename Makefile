.PHONY: setup run test teardown

# Pull images, build containers, and seed the local warehouse
setup:
	docker compose pull
	docker compose build
	docker compose up -d
	docker compose exec dagster-webserver bash -c "cd /opt/dagster/app/dbt_project && dbt seed --profiles-dir ."

# Start all services in the background
run:
	docker compose up -d

# Run dbt tests and Dagster asset checks
test:
	docker compose exec dagster-webserver bash -c "cd /opt/dagster/app/dbt_project && dbt test --profiles-dir ."
	docker compose exec dagster-webserver bash -c "cd /opt/dagster/app && dagster asset check --all"

# Stop and remove all containers and volumes
teardown:
	docker compose down -v
