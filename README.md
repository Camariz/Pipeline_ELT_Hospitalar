# HealthData Flow - Pipeline ELT Hospitalar

## Sobre o Projeto
Este projeto implementa um pipeline ELT (Extract, Load, Transform) completo para dados hospitalares. O objetivo é ingerir dados brutos de admissões, tratá-los e gerar KPIs de negócio para suporte à tomada de decisão.

**Aluno:** [Carolline de Araujo Mariz]

## Tecnologias Utilizadas
* **Orquestração:** Apache Airflow (Docker)
* **Processamento:** Python + DuckDB
* **Armazenamento:** Arquitetura Medalhão (Bronze/Silver/Gold) em sistema de arquivos local.
* **Formato:** CSV e Parquet.

## Arquitetura
O fluxo de dados segue a arquitetura Medalhão:
1.  **Bronze:** Ingestão de dados brutos (CSV) simulando um sistema hospitalar.
2.  **Silver:** Limpeza, tipagem e particionamento por departamento (Parquet).
3.  **Gold:** Agregação de KPIs mensais (Faturamento, Ticket Médio, Taxa de Mortalidade).

## Como Executar
1.  Tenha o Docker instalado.
2.  Clone este repositório.
3.  Execute: `docker-compose up --build`
4.  Acesse o Airflow em: `http://localhost:8081` (Login: admin/admin).
5.  Ative e dispare a DAG `hospital_elt_pipeline`.