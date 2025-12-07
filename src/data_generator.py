import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_hospital_data(output_path, num_rows=600000):
    print(f"Gerando {num_rows} registros de dados hospitalares...")
    
    np.random.seed(42)
    
    # IDs
    admission_ids = np.arange(1000000, 1000000 + num_rows)
    patient_ids = np.random.randint(1, 50000, num_rows)
    
    # Datas (últimos 2 anos)
    start_date = datetime(2023, 1, 1)
    days_range = 700
    random_days = np.random.randint(0, days_range, num_rows)
    admission_dates = [start_date + timedelta(days=int(x)) for x in random_days]
    
    # Tempo de internação (distribuição log-normal para ser realista)
    los = np.random.lognormal(mean=1.5, sigma=0.8, size=num_rows).astype(int)
    los = np.clip(los, 1, 60) # Mínimo 1 dia, máximo 60
    
    discharge_dates = [ad + timedelta(days=int(l)) for ad, l in zip(admission_dates, los)]
    
    # Categorias
    departments = ['Cardiologia', 'Ortopedia', 'Neurologia', 'Pediatria', 'Oncologia', 'Emergencia']
    depts_col = np.random.choice(departments, num_rows)
    
    outcomes = ['Alta', 'Transferencia', 'Obito']
    outcomes_probs = [0.85, 0.12, 0.03]
    outcomes_col = np.random.choice(outcomes, num_rows, p=outcomes_probs)
    
    # Custos (baseado no departamento + ruído)
    base_costs = {'Cardiologia': 5000, 'Ortopedia': 3000, 'Neurologia': 6000, 
                  'Pediatria': 2000, 'Oncologia': 8000, 'Emergencia': 1500}
    
    costs = [base_costs[d] * np.random.uniform(0.8, 1.5) * (l * 0.5) for d, l in zip(depts_col, los)]
    
    df = pd.DataFrame({
        'admission_id': admission_ids,
        'patient_id': patient_ids,
        'admission_date': admission_dates,
        'discharge_date': discharge_dates,
        'department': depts_col,
        'outcome': outcomes_col,
        'total_cost': np.round(costs, 2)
    })
    
    # Inserir alguns dados sujos propositalmente (para limpar na Silver)
    # Ex: Custo negativo ou nulo em 0.1% dos casos
    mask = np.random.choice([True, False], size=num_rows, p=[0.001, 0.999])
    df.loc[mask, 'total_cost'] = -100.0
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Arquivo gerado com sucesso em: {output_path}")

if __name__ == "__main__":
    generate_hospital_data("data/bronze/hospital_admissions.csv")