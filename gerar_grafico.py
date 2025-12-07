import pandas as pd
import matplotlib.pyplot as plt
import os

# 1. Ler o CSV da camada Gold
arquivo_csv = "data/gold/kpis_mensais_departamento.csv"

# Verificação básica
if not os.path.exists(arquivo_csv):
    print(" Erro: Arquivo CSV não encontrado. Rode o Airflow primeiro!")
    exit()

print(" Lendo dados...")
df = pd.read_csv(arquivo_csv)

# 2. Preparar os dados
# Vamos somar o faturamento por departamento (caso tenha mais de um mês)
df_agrupado = df.groupby('department')['faturamento_total'].sum().sort_values(ascending=True)

# 3. Criar o Gráfico
plt.figure(figsize=(10, 6)) # Tamanho da imagem

# Gráfico de barras horizontais (barh)
# Cor 'skyblue' (azul céu)
barras = df_agrupado.plot(kind='barh', color='skyblue', edgecolor='navy')

# 4. Embelezar
plt.title('Faturamento Total por Departamento (R$)', fontsize=16, fontweight='bold')
plt.xlabel('Faturamento (em Milhões)', fontsize=12)
plt.ylabel('Departamento', fontsize=12)
plt.grid(axis='x', linestyle='--', alpha=0.7) # Linhas de grade verticais

# Adicionar os valores na ponta das barras
for index, value in enumerate(df_agrupado):
    # Formata o valor para moeda (R$)
    label = f"R$ {value:,.2f}"
    plt.text(value, index, label, va='center', fontsize=10)

plt.tight_layout() # Ajusta para não cortar nada

# 5. Salvar e Mostrar
nome_imagem = "grafico_faturamento.png"
plt.savefig(nome_imagem, dpi=300) # Salva em alta qualidade
print(f" Gráfico salvo com sucesso: {nome_imagem}")

# Tenta abrir a imagem automaticamente (funciona no Windows)
try:
    os.startfile(nome_imagem)
except:
    pass