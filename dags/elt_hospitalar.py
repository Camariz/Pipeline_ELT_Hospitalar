from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import sys
import os

# Adiciona o caminho do projeto ao path para importar os módulos src
# Ajuste conforme seu ambiente Docker (geralmente /opt/airflow/)
sys.path.append("/opt/airflow/") 
from src.data_generator import generate_hospital_data
from src.processors import process_bronze_to_silver, process_silver_to_gold

# Configurações de Caminhos (DataOps: Centralizar configs)
BASE_DIR = "/opt/airflow/data" # Caminho dentro do Docker
BRONZE_PATH = f"{BASE_DIR}/bronze/hospital_admissions.csv"
SILVER_PATH = f"{BASE_DIR}/silver/hospital_admissions"
GOLD_PATH = f"{BASE_DIR}/gold/kpis_mensais_departamento.csv"

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'hospital_elt_pipeline',
    default_args=default_args,
    description='Pipeline ELT Hospitalar Bronze-Silver-Gold com DuckDB',
    schedule_interval='@daily',
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['saude', 'duckdb', 'medallion'],
) as dag:

    # 1. Simula a chegada do dado (Extract)
    t_ingest_bronze = PythonOperator(
        task_id='ingest_data_to_bronze',
        python_callable=generate_hospital_data,
        op_kwargs={'output_path': BRONZE_PATH, 'num_rows': 550000}
    )

    # 2. Transforma Bronze -> Silver (Clean & Conform)
    t_transform_silver = PythonOperator(
        task_id='transform_bronze_to_silver',
        python_callable=process_bronze_to_silver,
        op_kwargs={'input_path': BRONZE_PATH, 'output_path': SILVER_PATH}
    )

    # 3. Transforma Silver -> Gold (Aggregations & KPIs)
    t_transform_gold = PythonOperator(
        task_id='transform_silver_to_gold',
        python_callable=process_silver_to_gold,
        op_kwargs={'input_path': SILVER_PATH, 'output_path': GOLD_PATH}
    )

    # 4. Data Quality Check (Simples)
    t_quality_check = BashOperator(
        task_id='check_gold_file_exists',
        bash_command=f"ls -lh {GOLD_PATH}"
    )

    # Dependências
    t_ingest_bronze >> t_transform_silver >> t_transform_gold >> t_quality_check