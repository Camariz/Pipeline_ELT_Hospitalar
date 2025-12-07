import pandas as pd
import os

# Caminho do arquivo
arquivo = "data/gold/kpis_mensais_departamento.parquet"

print(f"--- LENDO COM PANDAS ---")
print(f"Arquivo: {arquivo}")

if os.path.exists(arquivo):
    try:
        # O Pandas lida muito bem com acentos no caminho
        df = pd.read_parquet(arquivo)
        
        print("\n✅ SUCESSO! AQUI ESTÃO SEUS KPIS:")
        print("-----------------------------------")
        # O to_string garante que mostre todas as colunas
        print(df.to_string())
        print("-----------------------------------")
    except Exception as e:
        print(f" Erro no Pandas: {e}")
else:
    print(" Arquivo não encontrado.")