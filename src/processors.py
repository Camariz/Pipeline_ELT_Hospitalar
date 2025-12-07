import duckdb
import os

DB_PATH = ":memory:" # DuckDB in-memory, processando arquivos direto do disco

def process_bronze_to_silver(input_path, output_path):
    """
    Lê CSV Bronze, tipa dados, limpa sujeira e salva em Parquet particionado.
    """
    os.makedirs(output_path, exist_ok=True)
    
    conn = duckdb.connect(DB_PATH)
    
    query = f"""
    SELECT 
        admission_id,
        patient_id,
        CAST(admission_date AS DATE) as admission_date,
        CAST(discharge_date AS DATE) as discharge_date,
        department,
        outcome,
        CAST(total_cost AS DECIMAL(10,2)) as total_cost,
        -- Coluna Derivada 1: Dias de Internação
        DATE_DIFF('day', CAST(admission_date AS DATE), CAST(discharge_date AS DATE)) as length_of_stay
    FROM read_csv_auto('{input_path}')
    WHERE total_cost > 0 -- Regra de Qualidade: Remover custos negativos
    """
    
    # Salvar em Parquet (colunar, comprimido)
    # Particionamento por Ano/Mês é boa prática para Data Lakes
    conn.execute(f"""
        COPY ({query}) TO '{output_path}' 
        (FORMAT PARQUET, PARTITION_BY (department), OVERWRITE_OR_IGNORE 1)
    """)
    print(f"Camada Silver gerada em {output_path}")

def process_silver_to_gold(input_path, output_path):
    """
    Lê Parquet Silver, agrega KPIs e salva em CSV (Texto) para fácil visualização.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    conn = duckdb.connect(DB_PATH)
    
    # Lê os dados da Silver
    silver_table = f"read_parquet('{input_path}/**/*.parquet')"
    
    query = f"""
    SELECT 
        department,
        STRFTIME(admission_date, '%Y-%m') as mes_referencia,
        COUNT(admission_id) as total_admissoes,
        SUM(total_cost) as faturamento_total,
        AVG(total_cost) as ticket_medio,
        AVG(length_of_stay) as media_dias_internacao,
        ROUND(COUNT(CASE WHEN outcome = 'Obito' THEN 1 END) * 100.0 / COUNT(*), 2) as taxa_mortalidade_pct
    FROM {silver_table}
    GROUP BY 1, 2
    ORDER BY 2 DESC, 3 DESC
    """
    
    # MUDANÇA AQUI: COPY ... TO ... (FORMAT CSV, HEADER)
    conn.execute(f"COPY ({query}) TO '{output_path}' (FORMAT CSV, HEADER)")
    print(f"Camada Gold gerada em CSV: {output_path}")

