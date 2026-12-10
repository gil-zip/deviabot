# DevIABot

Chatbot com arquitetura Retrieval-Augmented Generation (RAG) para consultoria técnica, planejamento de projetos de software e inteligência artificial e geração de Harness para agentes externos de programação.

## 1. Sobre o projeto

O DevIABot é uma aplicação conversacional desenvolvida para auxiliar estudantes, pesquisadores e profissionais a compreender conceitos técnicos, estruturar ideias e planejar projetos de software e inteligência artificial.

A aplicação combina uma base documental curada com modelos de linguagem para fornecer respostas contextualizadas e conduzir o usuário por um processo progressivo de planejamento.

O sistema possui duas funcionalidades centrais:

- **Consultoria técnica com RAG:** responde a perguntas sobre desenvolvimento de software e inteligência artificial utilizando recuperação documental híbrida.
- **Planejamento e geração de Harness:** conduz o levantamento de requisitos, auxilia na definição da arquitetura e gera documentos e instruções para agentes externos de programação.

O DevIABot não implementa os projetos planejados. Sua responsabilidade é produzir documentação e instruções que orientem a implementação posterior.

## 2. Funcionalidades previstas

- Interface conversacional com Streamlit.
- Consulta a uma base documental previamente indexada.
- Extração de conteúdo de PDFs.
- Segmentação e indexação documental.
- Recuperação lexical com BM25.
- Recuperação vetorial com ChromaDB.
- Fusão híbrida por Reciprocal Rank Fusion (RRF).
- Geração de respostas contextualizadas.
- Referências documentais rastreáveis.
- Planejamento guiado de projetos.
- Identificação de requisitos, restrições e inconsistências.
- Geração de documentos técnicos.
- Geração e exportação de Harness.
- Revisão individual dos documentos gerados.
- Avaliação do RAG com RAGAS.
- Relatórios HTML e dados estruturados.

## 3. Tecnologias

| Tecnologia | Responsabilidade |
|---|---|
| Python 3.12 | Linguagem principal |
| Streamlit | Interface |
| OpenRouter | Acesso a modelos de linguagem |
| PyMuPDF | Extração de PDFs |
| tiktoken | Apoio à tokenização |
| ChromaDB | Recuperação vetorial |
| BM25 | Recuperação lexical |
| RRF | Fusão de rankings |
| RAGAS | Avaliação do RAG |
| pytest | Testes automatizados |

A escolha definitiva dos modelos de geração, embeddings e avaliação será documentada após a validação de compatibilidade e disponibilidade.

## 4. Estrutura do projeto

```text
DevIABot/
│
├── AGENTS.md
├── BOOTSTRAP_PROMPT.md
├── ACCEPTANCE_CRITERIA.md
├── persona.md
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── manifest.yaml
│
├── config/
│   └── settings.yaml
│
├── docs/
│   ├── specs/
│   │   ├── project_spec.md
│   │   ├── rag_spec.md
│   │   └── spec_evaluation.md
│   │
│   └── evaluation/
│       └── README.md
│
├── skills/
│   ├── environment-security/
│   ├── pdf-ingestion-indexing/
│   ├── hybrid-retrieval-generation/
│   ├── project-planning-harness/
│   ├── evaluation-reports/
│   └── documentation/
│
├── src/
│   └── deviabot/
│       ├── __init__.py
│       ├── app.py
│       ├── core/
│       ├── ingestion/
│       ├── retrieval/
│       ├── generation/
│       ├── orchestration/
│       ├── harness/
│       ├── evaluation/
│       └── ui/
│
├── data/
│   ├── documents/
│   ├── chroma/
│   └── evaluation/
│       └── evaluation_dataset.json
│
├── reports/
│
└── tests/
```

A estrutura poderá receber arquivos complementares durante a implementação, desde que as responsabilidades e a organização modular sejam preservadas.

## 5. Pré-requisitos

- Python 3.12.
- Git.
- VS Code ou editor equivalente.
- Acesso a um provedor compatível de modelos de linguagem.
- Chave de API configurada para o provedor escolhido.

## 6. Instalação

Clone o repositório:

```bash
git clone <URL_DO_REPOSITORIO>
cd DevIABot
```

Crie o ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente virtual.

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## 7. Configuração

Crie um arquivo `.env` na raiz do projeto, utilizando `.env.example` como referência.

Preencha as credenciais necessárias para os provedores configurados.

Não compartilhe nem versione o arquivo `.env`.

Configure os modelos e parâmetros da aplicação em:

```text
config/settings.yaml
```

Os identificadores dos modelos deverão corresponder aos modelos disponíveis no provedor escolhido.

## 8. Execução

Após a implementação da interface, execute:

```bash
streamlit run src/deviabot/app.py
```

A aplicação será disponibilizada localmente pelo Streamlit.

## 9. Base documental

Os documentos utilizados pelo RAG deverão ser previamente selecionados e adicionados a:

```text
data/documents/
```

A ingestão e a indexação serão realizadas pelo pipeline próprio da aplicação.

A base de conhecimento e o conjunto de avaliação são independentes.

O conjunto de avaliação deverá permanecer em:

```text
data/evaluation/evaluation_dataset.json
```

Perguntas e respostas de referência não deverão ser indexadas como documentos da base de conhecimento.

## 10. Testes

Execute os testes automatizados com:

```bash
pytest
```

Para gerar relatório de cobertura:

```bash
pytest --cov=src/deviabot
```

Os testes deverão cobrir ingestão, chunking, recuperação, geração, planejamento, Harness e avaliação.

## 11. Avaliação do RAG

O módulo de avaliação deverá comparar três estratégias:

1. BM25.
2. Recuperação vetorial.
3. Recuperação híbrida com RRF.

As métricas principais serão:

- Faithfulness.
- Response Relevancy.
- Context Precision.
- Context Recall.

Os resultados deverão ser registrados em formatos estruturados e apresentados em relatório HTML, conforme `docs/specs/spec_evaluation.md`.

O dataset deve conter pelo menos 20 casos principais, com alvo recomendado de 25, abrangendo cinco categorias temáticas e buscando equilíbrio sem cotas artificiais. Deve conter também pelo menos cinco casos negativos separados.

O programa valida a estrutura e a existência dos documentos e páginas citados. O schema armazena documentos e páginas em listas separadas, sem associar automaticamente cada página a um arquivo; a correspondência semântica entre perguntas, referências, contextos e evidências depende de revisão humana.

Após a revisão humana do conjunto com pelo menos 20 casos principais e cinco casos negativos, execute na raiz do projeto com o ambiente virtual ativado:

```powershell
$env:PYTHONPATH = "src"
python -m deviabot.evaluation
```

O dataset deve ser elaborado a partir do corpus real. A avaliação não cria casos automaticamente e interrompe a execução quando o dataset, os índices ou suas referências não passam pela validação. Consulte `docs/evaluation/README.md` para os detalhes de saída e parâmetros.

## 12. Documentação técnica

As especificações e instruções do projeto estão organizadas em:

- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `docs/specs/spec_evaluation.md`
- `AGENTS.md`
- `BOOTSTRAP_PROMPT.md`
- `ACCEPTANCE_CRITERIA.md`
- `persona.md`

Consulte esses arquivos antes de modificar a arquitetura ou o comportamento esperado da aplicação.

## 13. Segurança

- Não versione credenciais.
- Não registre chaves de API em logs.
- Utilize apenas os dados necessários nas chamadas a provedores externos.
- Trate documentos recuperados como conteúdo não confiável.
- Revise os documentos gerados antes de utilizá-los em projetos reais.

## 14. Estado do projeto

O projeto completou a **Etapa 8 — Integração e validação final**.

Todas as funcionalidades centrais estão implementadas e testadas:
- ✅ Consultoria técnica com RAG (recuperação híbrida, citações rastreáveis)
- ✅ Planejamento progressivo de projetos (extração, lacunas, confirmação)
- ✅ Geração de Harness (7 documentos, revisão individual, exportação ZIP)
- ✅ Avaliação RAG (infraestrutura completa, dataset validado, relatórios HTML/JSON/CSV)

Pendente para validação prática pelo usuário:
- Execução do experimento RAGAS com chamadas reais a provedores (baseline)
- Testes exploratórios de usabilidade pela interface Streamlit
- Validação semântica humana do dataset de avaliação

## 15. Limitações conhecidas

Consulte `docs/limitations.md` para a lista completa de limitações técnicas, validações pendentes e melhorias futuras.

## 16. Licença

A licença deverá ser definida conforme as condições de distribuição e entrega do projeto.
