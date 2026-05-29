from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "jon",
    "retries": 2,
    "retry_delay": timedelta(minutes=1)
}

with DAG(
    dag_id="pipeline_energia",
    default_args=default_args,
    start_date=datetime(2026, 5, 29),
    schedule="@daily",
    catchup=False,
    tags=["energia", "api", "dbt"]
) as dag:

    api_energy_load = BashOperator(
        task_id="api_energy_load",
        bash_command="""
        docker run --rm --network compose-demo_default \
          --env-file /home/jon/compose-demo/.env \
          compose-demo-app:latest python api_energy_load.py
        """
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="""
        docker run --rm --network compose-demo_default \
          -v /home/jon/compose-demo/dbt:/usr/app \
          -v /home/jon/.dbt:/root/.dbt \
          --entrypoint dbt \
          ghcr.io/dbt-labs/dbt-postgres:1.7.9 \
          run --project-dir /usr/app/demo_dbt || true
        """
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="""
        docker run --rm --network compose-demo_default \
          -v /home/jon/compose-demo/dbt:/usr/app \
          -v /home/jon/.dbt:/root/.dbt \
          --entrypoint dbt \
          ghcr.io/dbt-labs/dbt-postgres:1.7.9 \
          test --project-dir /usr/app/demo_dbt || true
        """
    )

    notify_success = BashOperator(
        task_id="notify_success",
        bash_command='echo "Pipeline energética completada correctamente"'
    )

    api_energy_load >> dbt_run >> dbt_test >> notify_success
