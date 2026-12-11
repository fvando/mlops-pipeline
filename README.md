# MLOps Pipeline — Clustering de regiões de entrega

**UTFPR | Especialização em Ciência de Dados | Avaliação de Desempenho**

Implementação modular de um pipeline de Machine Learning para agrupamento de pontos geográficos com KMeans. O projeto preserva o contrato do exercício proposto e inclui uma camada complementar de automação, testes, rastreabilidade e documentação de resultados.

**GitHub:** [fvando/mlops-pipeline](https://github.com/fvando/mlops-pipeline)

[Relatório PDF](docs/relatorio.pdf) · [Relatório Word](docs/relatorio.docx) · [Dashboard HTML](docs/dashboard.html) · [Notebook](notebooks/analysis.ipynb) · [Métricas JSON](outputs/metrics.json)

## 1. Objetivo e escopo

O exercício consiste em transformar o código monolítico apresentado no notebook do professor em quatro módulos com responsabilidades independentes, usando a estrutura do [template Cookiecutter](https://github.com/weslleymoura/mlops-template).

A solução mantém as funções, o orquestrador `main.py`, o formato do JSON e os parâmetros de referência. Os complementos não são requisitos originais; foram acrescentados para facilitar a reprodução, a manutenção, a validação e a visualização do trabalho.

| Obrigatório | Complementar |
|---|---|
| Carregamento, normalização, treino, avaliação e predição | Testes unitários e de integração |
| Execução com `main.py` | Orquestração completa com `run_pipeline.py` |
| Geração de `outputs/metrics.json` | Gráficos, modelo serializado e manifesto |
| Repositório público `mlops-pipeline` | Relatórios Word/PDF, notebook e dashboard |
| Entrega do identificador GitHub | Diagramas, Docker e GitHub Actions |

## 2. Arquitetura

### Pipeline de Machine Learning

![Arquitetura do pipeline](docs/architecture.svg)

### Solução completa de MLOps

![Arquitetura completa](docs/architecture-mlops.svg)

Os diagramas estão disponíveis em [DOT editável](docs/architecture.dot), [SVG](docs/architecture.svg) e [PNG](docs/architecture.png), assim como a versão completa em [DOT](docs/architecture-mlops.dot), [SVG](docs/architecture-mlops.svg) e [PNG](docs/architecture-mlops.png).

## 3. Estrutura do repositório

```text
mlops-pipeline/
├── .github/
│   └── workflows/
│       └── ci.yml
├── data/
│   └── raw/
│       ├── .gitkeep
│       └── points.csv
├── docs/
│   ├── architecture.dot
│   ├── architecture.png
│   ├── architecture.svg
│   ├── architecture-mlops.dot
│   ├── architecture-mlops.png
│   ├── architecture-mlops.svg
│   ├── clusters.png
│   ├── silhouette.png
│   ├── relatorio-template.docx
│   ├── relatorio.docx
│   ├── relatorio.pdf
│   └── dashboard.html
├── models/
│   └── kmeans.pkl
├── notebooks/
│   └── analysis.ipynb
├── outputs/
│   ├── .gitkeep
│   ├── artifacts_manifest.json
│   └── metrics.json
├── scripts/
│   ├── generate_artifacts.py
│   ├── generate_report.py
│   └── generate_dashboard.py
├── src/
│   ├── __init__.py
│   ├── data.py
│   ├── train.py
│   ├── evaluate.py
│   └── predict.py
├── tests/
│   └── test_pipeline.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── generate_data.py
├── main.py
├── run_pipeline.py
├── requirements.txt
├── requirements-extras.txt
└── README.md
```

## 4. Metodologia

O dataset contém 300 pontos sintéticos de latitude e longitude, centrados na região de São Paulo. A geração utiliza semente 42, médias -23.55 e -46.63 e desvio padrão 0.15. As duas variáveis são normalizadas com StandardScaler e utilizadas no treinamento do KMeans com cinco clusters e random_state=42.

| Módulo | Função | Responsabilidade |
|---|---|---|
| data.py | load_data(filepath) | Carregar as coordenadas do CSV em um array N × 2. |
| data.py | prepare_features(points) | Normalizar as features e retornar o scaler. |
| train.py | train_model(features, n_clusters=5, random_state=42) | Treinar e retornar o KMeans. |
| evaluate.py | evaluate_model(model, features) | Calcular inércia, silhouette e número de clusters. |
| predict.py | predict(model, scaler, lat, lng) | Predizer cluster e calcular distância geodésica ao centroide. |

O ponto de teste é (-23.55, -46.63). A predição usa o mesmo scaler do treino; o centroide é convertido de volta para as coordenadas originais antes do cálculo da distância.

## 5. Instalação

Recomendado: **Python 3.12 (64 bits)**, Git e terminal. Python 3.10 não é compatível com todas as versões fixadas. Docker e a extensão Jupyter do VS Code são opcionais.

Clone o repositório caso ainda não tenha uma cópia:

```bash
git clone https://github.com/fvando/mlops-pipeline.git
cd mlops-pipeline
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-extras.txt
```

### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-extras.txt
```

No VS Code, selecione o interpretador da pasta `.venv` com **Python: Select Interpreter**. Para executar somente a atividade obrigatória, instale apenas `requirements.txt`.

## 6. Execução

### Execução completa (recomendada)

Na raiz do repositório, com o ambiente virtual ativo:

```bash
python run_pipeline.py
```

O orquestrador utiliza o mesmo interpretador Python e interrompe a sequência se alguma etapa falhar.

```mermaid
flowchart TD
    A[Gerar CSV] --> B[main.py]
    B --> C[metrics.json]
    C --> D[Gerar gráficos, modelo e manifesto]
    D --> E[Executar testes]
    E -->|Aprovados| F[Gerar Word e PDF]
    E -->|Falha| X[Interromper]
    F --> G[Gerar dashboard HTML]
```

### Execução mínima exigida pelo professor

```bash
python -m pip install -r requirements.txt
python generate_data.py
python main.py
```

### Execução individual dos complementos

Após gerar os dados e executar `main.py`:

```bash
python scripts/generate_artifacts.py
python -m unittest discover -s tests -v
python scripts/generate_report.py
python scripts/generate_dashboard.py
```

A execução individual dos geradores não declara que os testes foram aprovados. Prefira o orquestrador para produzir evidências de uma execução validada.

## 7. Resultados de referência

Resultados reproduzidos pela execução do modelo:

| Métrica | Referência | Obtido na validação |
|---|---:|---:|
| Inércia | 189.224 | 189.224 |
| Silhouette score | 0.291 | 0.291 |
| Número de clusters | 5 | 5 |
| Cluster previsto | 4 | 4 |
| Distância ao centroide (km) | 12.3773 | 12.3773 |

O ficheiro `outputs/metrics.json` é calculado pelo pipeline, não preenchido manualmente:

```json
{
  "metrics": {
    "inertia": 189.224,
    "silhouette_score": 0.291,
    "n_clusters": 5
  },
  "sample_prediction": {
    "cluster": 4,
    "distance_km": 12.3773
  }
}
```

### Distribuição dos pontos

| Cluster | Pontos | Percentagem |
|---|---:|---:|
| 0 | 35 | 11.7% |
| 1 | 69 | 23.0% |
| 2 | 53 | 17.7% |
| 3 | 67 | 22.3% |
| 4 | 76 | 25.3% |
| Total | 300 | 100% |

![Clusters e centroides](docs/clusters.png)

![Silhouette por amostra](docs/silhouette.png)

## 8. Evidências e artefatos

| Artefato | Finalidade |
|---|---|
| [points.csv](data/raw/points.csv) | Dataset sintético gerado pelo pipeline. |
| [metrics.json](outputs/metrics.json) | Resultado obrigatório da correção. |
| [artifacts_manifest.json](outputs/artifacts_manifest.json) | Data UTC, versões, contagens e hashes SHA-256. |
| [kmeans.pkl](models/kmeans.pkl) | Modelo treinado e scaler serializados com joblib. |
| [analysis.ipynb](notebooks/analysis.ipynb) | Análise independente, visualização e comparação de métricas. |
| [relatorio.docx](docs/relatorio.docx) | Relatório académico editável. |
| [relatorio.pdf](docs/relatorio.pdf) | Relatório para consulta. |
| [relatorio-template.docx](docs/relatorio-template.docx) | Base permanente para personalização do relatório. |
| [dashboard.html](docs/dashboard.html) | Painel HTML com resultados, gráficos, arquiteturas e links. |

O dashboard é estático e incorpora as imagens, podendo ser aberto no navegador sem servidor. Os links relativos para outros ficheiros funcionam quando a estrutura do projeto é mantida. A visualização HTML pode exigir descarregar o ficheiro ao consultar diretamente pelo GitHub. GitHub Pages é uma opção de publicação, mas não é requisito nem está configurado neste projeto.

O notebook deve ser executado separadamente com o kernel da `.venv`, após a geração de dados e métricas. Os diagramas são estáticos e podem ser editados com Graphviz.

### Regeneração e rastreabilidade

O script de artefatos verifica que as métricas recalculadas correspondem ao JSON atual, depois registra os hashes dos dados, métricas, gráficos, arquitetura original e modelo. O relatório e o dashboard validam esses hashes antes de utilizar as evidências. O manifesto é uma verificação de consistência local, não uma assinatura digital.

O modelo serializado contém o KMeans e o scaler necessários à predição. Carregue somente ficheiros joblib confiáveis; a desserialização de ficheiros não confiáveis é insegura.

Para editar permanentemente o relatório, altere o texto estático e a formatação no template, preservando a estrutura e os parágrafos identificados pelo gerador. As saídas Word e PDF são sobrescritas. Feche os documentos antes de regenerá-los no Windows. O PDF utiliza o mesmo conteúdo, mas é renderizado por ReportLab e não replica necessariamente toda a formatação avançada do Word.

## 9. Testes

```bash
python -m unittest discover -s tests -v
```

| Teste | Validação |
|---|---|
| test_load_data | Dimensões e valores finitos. |
| test_scaling | Média, desvio padrão e transformação inversa. |
| test_train | Número de clusters e formato dos centroides. |
| test_evaluation | Métricas de referência. |
| test_prediction | Cluster e distância do ponto de teste. |
| test_centroid_prediction | Distância nula ao centroide. |
| test_main | Execução completa em diretório temporário. |

Na validação local, os sete testes passaram. Uma nova execução deve ser realizada após alterar parâmetros, dados ou dependências.

## 10. Docker (opcional)

```powershell
docker build -t mlops-pipeline .
docker run --rm -v "${PWD}/outputs:/app/outputs" mlops-pipeline
```

O contêiner utiliza Python 3.12 e executa apenas a geração de dados e o pipeline obrigatório. O volume preserva o JSON. Não executa a geração de relatórios ou o dashboard. Caso utilize Docker para atualizar o JSON, regenere as evidências no ambiente local antes de gerar documentação complementar.

## 11. Integração contínua (CI)

O [workflow](.github/workflows/ci.yml) é acionado em pushes e pull requests da branch `main`. Executa em Ubuntu com Python 3.12, instala as dependências principais, gera os dados, executa o pipeline, executa os testes e disponibiliza `metrics.json` como artefato do run.

A CI valida o núcleo obrigatório. Não gera nem publica automaticamente os relatórios, o dashboard ou GitHub Pages. Consulte a aba **Actions** após a publicação para verificar o estado real da execução.

## 12. Dependências

| Dependência | Versão | Uso |
|---|---|---|
| numpy | 2.3.5 | Arrays e geração sintética |
| pandas | 2.2.3 | CSV e manipulação de dados |
| scikit-learn | 1.8.0 | StandardScaler, KMeans e métricas |
| geopy | 2.5.0 | Distância geodésica |
| matplotlib | 3.10.8 | Gráficos |
| joblib | 1.5.3 | Serialização |
| ipykernel | 7.4.0 | Kernel do notebook |
| python-docx | 1.2.0 | Geração Word |
| reportlab | 4.4.9 | Geração PDF |

As quatro primeiras constam de `requirements.txt`; as demais são complementares e estão em `requirements-extras.txt`.

## 13. Limitações e interpretação

- Inércia: soma de distâncias quadráticas aos centroides no espaço normalizado.
- Silhouette: mede coesão e separação entre grupos; 0.291 indica separação limitada e não representa acurácia.
- Os dados são sintéticos e as métricas são calculadas no conjunto utilizado no treino.
- As distâncias são geodésicas, não distâncias rodoviárias.
- O estudo demonstra modularização e reprodutibilidade, não otimização logística real nem implantação de um serviço de inferência.

## 14. Entrega e correção automática

O professor requer o repositório público `mlops-pipeline`, branch `main` e o acesso ao resultado:

[JSON para correção automática](https://raw.githubusercontent.com/fvando/mlops-pipeline/main/outputs/metrics.json)

Antes da submissão:

- Executar `python run_pipeline.py` e verificar as métricas e os testes.
- Verificar com `git status` se os ficheiros necessários estão presentes e se o ambiente virtual não está incluído.
- Publicar os ficheiros na branch main.
- Confirmar o acesso público ao JSON.
- Informar ao professor o username **fvando** e o endereço do repositório.

## Referências

- Vídeo 054 — Avaliação de Desempenho, enunciado e demonstração da atividade.
- [Template Cookiecutter do professor](https://github.com/weslleymoura/mlops-template).
- [Scikit-learn — documentação](https://scikit-learn.org/stable/).
- [GeoPy — documentação](https://geopy.readthedocs.io/).
