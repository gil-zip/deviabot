# BOOTSTRAP_PROMPT.md

# Inicialização e Implementação do DevIABot

## 1. Objetivo

Este documento orienta o agente de programação na inicialização do repositório, análise das especificações e implementação incremental do DevIABot.

O objetivo não é solicitar a construção imediata de toda a aplicação, mas estabelecer uma sequência organizada de trabalho, garantindo que cada etapa seja implementada, testada e validada antes de avançar.

O agente deverá seguir as diretrizes de `AGENTS.md`.

## 2. Contexto do projeto

O DevIABot é um chatbot conversacional baseado em Retrieval-Augmented Generation (RAG), destinado principalmente a estudantes e pesquisadores que desejam estruturar projetos de software e inteligência artificial.

O produto possui duas funcionalidades centrais:

1. Consultoria técnica fundamentada em uma base documental curada.
2. Planejamento de projetos com geração de documentos técnicos e Harness para agentes externos de programação.

O DevIABot não implementará os projetos dos usuários. Sua função será preparar o planejamento, as especificações e as instruções necessárias para orientar a implementação por ferramentas externas.

## 3. Documentos obrigatórios

Antes de iniciar a implementação, leia integralmente:

- `AGENTS.md`
- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `docs/specs/spec_evaluation.md`
- `ACCEPTANCE_CRITERIA.md`
- `persona.md`
- `config/settings.yaml`
- `manifest.yaml`

Identifique:

- Requisitos funcionais.
- Requisitos não funcionais.
- Componentes arquiteturais.
- Fluxos principais.
- Critérios de aceitação.
- Decisões ainda configuráveis.
- Dependências entre módulos.

Não substitua as especificações por interpretações próprias.

## 4. Regras de execução

Antes de qualquer implementação:

1. Verifique a estrutura atual do repositório.
2. Identifique os arquivos existentes.
3. Preserve documentos e alterações já realizadas pelo desenvolvedor.
4. Não sobrescreva arquivos existentes sem analisar seu conteúdo.
5. Não crie implementações duplicadas.
6. Não introduza dependências sem justificativa.
7. Não escolha modelos ou provedores sem verificar compatibilidade.

Se algum documento obrigatório estiver ausente, informe a ausência e solicite a disponibilização do arquivo. Não invente seu conteúdo.

## 5. Etapas de implementação

### Etapa 0 — Análise e preparação do ambiente

Objetivo: validar a estrutura e preparar o ambiente de desenvolvimento.

Atividades:

- Inspecionar o repositório.
- Conferir os documentos obrigatórios.
- Verificar a versão do Python.
- Criar e ativar o ambiente virtual `.venv`.
- Verificar as dependências.
- Validar a configuração inicial.
- Criar a estrutura de diretórios definida na especificação.
- Configurar o carregamento de variáveis de ambiente.
- Preparar a estrutura de testes.

Entregáveis:

- Estrutura inicial do projeto.
- Ambiente virtual funcional.
- Dependências instaláveis.
- Arquivos de configuração organizados.
- Testes iniciais de configuração.

Critério para avançar: a aplicação deverá possuir uma base executável e organizada, ainda que sem funcionalidades completas.

### Etapa 1 — Fundação da aplicação

Objetivo: estabelecer a estrutura interna do sistema.

Atividades:

- Implementar carregamento de configurações.
- Implementar tratamento centralizado de erros.
- Implementar logging.
- Definir estruturas de dados compartilhadas.
- Criar os pontos de entrada da aplicação.
- Preparar interfaces para provedores externos.
- Criar a interface inicial em Streamlit.

Entregáveis:

- Aplicação inicial executável.
- Configuração centralizada.
- Estrutura modular.
- Testes unitários da fundação.

### Etapa 2 — Ingestão e indexação documental

Objetivo: construir a base de conhecimento.

Atividades:

- Implementar leitura de PDFs com PyMuPDF.
- Extrair texto e metadados.
- Implementar chunking conforme `rag_spec.md`.
- Preservar identificação de documentos, páginas e segmentos.
- Implementar geração de embeddings.
- Implementar armazenamento vetorial no ChromaDB.
- Implementar indexação lexical BM25.
- Implementar controle de reindexação e consistência da base.

Entregáveis:

- Pipeline de ingestão.
- Base vetorial persistente.
- Índice lexical.
- Metadados rastreáveis.
- Testes unitários e de integração.

Critério para avançar: documentos de teste devem ser extraídos, segmentados e recuperados corretamente.

### Etapa 3 — Recuperação híbrida e geração

Objetivo: implementar o pipeline RAG completo.

Atividades:

- Implementar recuperação vetorial.
- Implementar recuperação lexical.
- Implementar fusão por RRF.
- Implementar montagem do contexto.
- Integrar o modelo gerador.
- Implementar instruções de geração.
- Implementar referências às fontes.
- Implementar tratamento de ausência de contexto.
- Registrar informações de rastreabilidade e tempos.

Entregáveis:

- Pipeline RAG funcional.
- Consultas com recuperação híbrida.
- Respostas fundamentadas.
- Referências documentais.
- Testes dos componentes.

### Etapa 4 — Interface conversacional

Objetivo: disponibilizar a consultoria técnica ao usuário.

Atividades:

- Implementar interface de chat.
- Integrar histórico da sessão.
- Conectar interface ao pipeline RAG.
- Exibir respostas e referências.
- Tratar erros de forma compreensível.
- Implementar início de nova conversa.

Entregáveis:

- Chat funcional em Streamlit.
- Histórico durante a sessão.
- Exibição das fontes.
- Testes funcionais do fluxo.

### Etapa 5 — Planejamento de projetos

Objetivo: implementar o fluxo guiado de estruturação de projetos.

Atividades:

- Implementar estrutura de dados do projeto.
- Definir estados e etapas do planejamento.
- Implementar levantamento progressivo de requisitos.
- Identificar informações ausentes.
- Identificar inconsistências.
- Auxiliar na definição de arquitetura e tecnologias.
- Organizar escopo, restrições e etapas.
- Integrar a persona do chatbot.
- Permitir revisão e consolidação do planejamento.

Entregáveis:

- Fluxo conversacional de planejamento.
- Estrutura de dados independente da interface.
- Interface de revisão.
- Testes do fluxo de planejamento.

### Etapa 6 — Geração e exportação do Harness

Objetivo: transformar o planejamento consolidado em artefatos de implementação.

Atividades:

- Definir os tipos de artefatos gerados.
- Gerar especificações técnicas.
- Gerar instruções para agentes externos.
- Gerar critérios de aceitação.
- Gerar arquivos de configuração e documentação pertinentes.
- Permitir revisão individual dos documentos.
- Permitir atualização de documentos.
- Implementar exportação organizada do conjunto aprovado.

Entregáveis:

- Gerador de documentos.
- Gerador de Harness.
- Interface de revisão.
- Exportação dos artefatos.
- Testes de geração e exportação.

A geração do Harness deverá ser coerente com o planejamento consolidado e não poderá inventar decisões não aprovadas pelo usuário.

### Etapa 7 — Avaliação do RAG

Objetivo: implementar os experimentos e relatórios definidos em `docs/specs/spec_evaluation.md`.

Atividades:

- Implementar leitura do `data/evaluation/evaluation_dataset.json`.
- Validar os casos de avaliação.
- Implementar execução BM25-only.
- Implementar execução vetorial-only.
- Implementar execução híbrida.
- Integrar RAGAS.
- Calcular as métricas definidas na especificação.
- Registrar evidências e tempos.
- Implementar armazenamento dos resultados.
- Gerar relatórios HTML.
- Exportar resultados estruturados em JSON e CSV.
- Implementar tratamento de falhas e execuções incompletas.

Entregáveis:

- Módulo de avaliação.
- Execução reproduzível dos experimentos.
- Resultados estruturados.
- Relatório HTML.
- Testes do módulo.

### Etapa 8 — Integração e validação final

Objetivo: validar o sistema integrado.

Atividades:

- Executar todos os testes automatizados.
- Verificar os critérios de aceitação.
- Testar os principais fluxos de utilização.
- Revisar o tratamento de erros.
- Revisar segurança e privacidade.
- Verificar instalação em ambiente limpo.
- Atualizar documentação.
- Atualizar `manifest.yaml`.
- Registrar limitações conhecidas.

Entregáveis:

- Aplicação integrada.
- Testes executados.
- Documentação final.
- Relatórios de avaliação.
- Manifest atualizado.
- Lista de limitações e melhorias futuras.

## 6. Regras para cada etapa

Para cada etapa:

1. Apresente um plano objetivo.
2. Identifique os arquivos que serão criados ou alterados.
3. Implemente somente o escopo da etapa atual.
4. Execute os testes pertinentes.
5. Corrija os erros encontrados.
6. Atualize a documentação.
7. Informe os critérios atendidos e pendentes.

Não avance automaticamente para uma etapa posterior quando a etapa atual possuir falhas críticas ou decisões arquiteturais não resolvidas.

## 7. Decisões técnicas ainda abertas

Algumas escolhas deverão ser verificadas antes de serem fixadas:

- Modelo de geração.
- Modelo de embeddings.
- Provedor de embeddings, caso o OpenRouter não ofereça uma opção adequada.
- Biblioteca específica para BM25.
- Compatibilidade entre tokenizer e modelo selecionado.
- Modelo avaliador utilizado pelo RAGAS.
- Versões definitivas das dependências.

Não escolha essas tecnologias apenas por conveniência. Considere compatibilidade, disponibilidade, limites, custo e facilidade de reprodução.

## 8. Resultado esperado

Ao final da sequência, o DevIABot deverá possuir:

- Interface conversacional.
- Consultoria técnica com RAG.
- Base documental curada.
- Recuperação híbrida.
- Referências rastreáveis.
- Planejamento guiado de projetos.
- Geração de documentos técnicos.
- Geração e exportação de Harness.
- Revisão dos artefatos pelo usuário.
- Avaliação experimental do RAG.
- Relatórios HTML e dados estruturados.
- Testes automatizados.
- Documentação de instalação e utilização.

## 9. Primeira ação solicitada

Inicie exclusivamente pela **Etapa 0 — Análise e preparação do ambiente**.

Não implemente funcionalidades completas do produto nesta primeira execução.

Primeiro, apresente um diagnóstico do repositório, dos documentos disponíveis, da estrutura existente e do ambiente. Em seguida, proponha as alterações necessárias para preparar a fundação do projeto.

Aguarde validação do desenvolvedor antes de executar operações que possam sobrescrever arquivos ou remover conteúdo existente.