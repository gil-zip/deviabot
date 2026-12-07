---
name: project-planning-harness
description: Orienta a implementação do fluxo conversacional de descoberta, levantamento de requisitos, planejamento técnico, organização de dados do projeto, geração, revisão e exportação de documentos Harness. Consultar ao implementar ou modificar essas funcionalidades.
---

# Skill: Project Planning & Harness

## 1. Objetivo

Orientar a implementação das duas funcionalidades centrais do DevIABot relacionadas à estruturação de projetos:

1. Planejamento conversacional guiado.
2. Geração de documentos e instruções Harness.

O sistema deverá transformar ideias iniciais em projetos tecnicamente estruturados, produzindo artefatos que possam orientar agentes externos de programação.

## 2. Fontes de referência

Consultar:

- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `ACCEPTANCE_CRITERIA.md`
- `persona.md`
- `BOOTSTRAP_PROMPT.md`

A especificação funcional do projeto é a principal fonte de requisitos desta Skill.

## 3. Limite de responsabilidade

O DevIABot deverá planejar, estruturar e documentar projetos.

Não deverá:

- Implementar automaticamente o software planejado.
- Executar agentes externos de programação.
- Controlar VS Code ou outros ambientes de desenvolvimento.
- Modificar repositórios externos.
- Executar deploy.
- Validar automaticamente o software implementado por terceiros.

A implementação e execução dos projetos planejados serão responsabilidade do usuário e dos agentes externos que ele escolher.

## 4. Planejamento conversacional

### 4.1. Princípio de funcionamento

O planejamento deverá ocorrer por meio de uma conversa progressiva.

O usuário não deverá ser obrigado a fornecer todas as informações em uma única mensagem ou formulário.

O chatbot deverá compreender o estágio atual do planejamento e solicitar informações conforme a necessidade.

### 4.2. Etapas do planejamento

O fluxo deverá contemplar:

1. Descoberta da ideia.
2. Compreensão do problema e dos objetivos.
3. Identificação dos usuários e envolvidos.
4. Levantamento de requisitos funcionais.
5. Levantamento de requisitos não funcionais.
6. Identificação de restrições e dependências.
7. Definição do escopo.
8. Planejamento técnico.
9. Organização das etapas de implementação.
10. Definição dos critérios de aceitação.
11. Consolidação das decisões.
12. Geração documental.
13. Revisão e aprovação.

As etapas não deverão ser tratadas como um questionário rígido. O sistema poderá antecipar, retomar ou aprofundar assuntos quando isso for necessário.

### 4.3. Perguntas progressivas

As perguntas deverão:

- Ser claras e contextualizadas.
- Evitar solicitações redundantes.
- Considerar respostas anteriores.
- Identificar lacunas relevantes.
- Explicar decisões técnicas quando necessário.
- Evitar sobrecarregar o usuário com detalhes prematuros.

Fazer uma pergunta por vez quando houver uma única informação essencial pendente.

Quando várias informações independentes precisarem ser coletadas, agrupá-las apenas se isso facilitar a experiência.

### 4.4. Identificação de lacunas

O sistema deverá identificar:

- Informações ausentes.
- Requisitos ambíguos.
- Contradições.
- Restrições incompatíveis.
- Dependências não consideradas.
- Decisões técnicas ainda não justificadas.

Não preencher lacunas relevantes com suposições apresentadas como decisões do usuário.

Quando precisar sugerir uma solução provisória, identificá-la como proposta pendente de confirmação.

## 5. Representação estruturada do projeto

O planejamento não deverá depender exclusivamente do histórico textual da conversa.

Manter uma representação estruturada dos dados do projeto, organizada por categorias como:

- Identificação e descrição.
- Problema e objetivos.
- Público-alvo.
- Requisitos funcionais.
- Requisitos não funcionais.
- Escopo e exclusões.
- Restrições.
- Arquitetura.
- Tecnologias.
- Integrações.
- Dados.
- Segurança.
- Etapas de implementação.
- Critérios de aceitação.
- Decisões e justificativas.
- Pendências.

A estrutura deverá permitir atualizar informações sem perder decisões anteriores.

Cada informação relevante deverá, sempre que possível, manter seu estado:

- Informada pelo usuário.
- Sugerida pelo DevIABot.
- Confirmada pelo usuário.
- Pendente de confirmação.
- Descartada.

A implementação poderá utilizar modelos de dados tipados e validação, desde que preserve essa finalidade.

## 6. Planejamento técnico

O DevIABot deverá auxiliar o usuário a definir:

- Arquitetura geral.
- Componentes principais.
- Responsabilidades dos módulos.
- Tecnologias.
- Integrações externas.
- Organização de diretórios.
- Etapas de implementação.
- Dependências.
- Riscos e limitações.
- Critérios de aceitação.

As recomendações técnicas deverão considerar o escopo, as restrições e o nível de complexidade do projeto.

Quando a base documental possuir informações relevantes, o RAG poderá fundamentar as recomendações.

Não apresentar uma escolha tecnológica como obrigatória quando houver alternativas razoáveis.

Explicar decisões importantes e suas consequências.

## 7. Consolidação do planejamento

Antes de gerar o Harness, o sistema deverá apresentar uma visão consolidada do projeto.

Essa consolidação deverá permitir identificar:

- Objetivos.
- Escopo.
- Requisitos.
- Arquitetura proposta.
- Tecnologias.
- Restrições.
- Etapas.
- Critérios de aceitação.
- Pendências relevantes.

O usuário deverá poder corrigir ou complementar as informações.

Não considerar o planejamento concluído quando houver contradições importantes ou decisões críticas sem tratamento.

## 8. Geração de documentos

### 8.1. Princípios

Os documentos deverão ser gerados a partir da representação estruturada do projeto e das decisões consolidadas.

Não utilizar somente o histórico bruto da conversa como fonte.

Os documentos deverão:

- Ser coerentes entre si.
- Utilizar terminologia consistente.
- Preservar requisitos e decisões aprovadas.
- Distinguir decisões de propostas.
- Evitar contradições.
- Ser adequados ao projeto específico.

### 8.2. Tipos de artefatos

Conforme a complexidade do projeto, poderão ser gerados:

- Especificação geral.
- Especificações técnicas.
- Requisitos funcionais e não funcionais.
- Critérios de aceitação.
- Arquitetura.
- Estrutura de diretórios.
- `AGENTS.md`.
- `BOOTSTRAP_PROMPT.md`.
- `persona.md`.
- Skills específicas.
- Arquivos de configuração.
- `README.md`.
- Documentos auxiliares.

Nem todo projeto precisará de todos os arquivos.

O Harness deverá ser adaptável, evitando gerar documentos desnecessários.

### 8.3. Instruções para agentes externos

Os documentos deverão orientar o agente externo sobre:

- Objetivo do projeto.
- Contexto e escopo.
- Arquitetura.
- Responsabilidades.
- Tecnologias.
- Restrições.
- Sequência de implementação.
- Critérios de aceitação.
- Testes.
- Validação.
- Documentação.

O DevIABot não deverá assumir que o usuário utiliza um agente específico.

As instruções deverão ser suficientemente genéricas para serem utilizadas por agentes externos compatíveis com os formatos produzidos.

### 8.4. Consistência entre artefatos

Antes de disponibilizar o Harness, verificar:

- Se os requisitos estão refletidos nas especificações.
- Se a arquitetura atende aos requisitos.
- Se os critérios de aceitação são verificáveis.
- Se o `AGENTS.md` não contradiz as especificações.
- Se o `BOOTSTRAP_PROMPT.md` segue a sequência definida.
- Se os arquivos de configuração correspondem às decisões documentadas.
- Se as Skills estão alinhadas às responsabilidades do projeto.

Não gerar documentos isolados sem verificar a consistência do conjunto.

## 9. Revisão e aprovação

O usuário deverá revisar os artefatos antes de considerá-los finais.

O sistema deverá permitir:

1. Visualizar um documento completo.
2. Solicitar alterações.
3. Atualizar individualmente um artefato.
4. Preservar decisões já aprovadas.
5. Apresentar a versão revisada integralmente.
6. Registrar o estado de aprovação.

A revisão de um documento não deverá modificar silenciosamente outros documentos.

Quando uma alteração afetar vários artefatos, o sistema deverá identificar os documentos potencialmente impactados e propor suas atualizações.

Não marcar automaticamente um documento como aprovado.

## 10. Exportação do Harness

Os artefatos aprovados deverão poder ser exportados em estrutura organizada.

A exportação inicial deverá permitir gerar um arquivo ZIP contendo os documentos e diretórios do Harness.

Preservar:

- Nomes dos arquivos.
- Hierarquia de diretórios.
- Extensões.
- Conteúdo.
- Codificação adequada.

Não incluir credenciais ou arquivos locais sensíveis na exportação.

## 11. Uso da LLM

A geração deverá utilizar o provedor configurado e abstraído.

Para dados estruturados:

- Definir esquemas de saída.
- Validar respostas.
- Tratar campos ausentes.
- Tratar valores inválidos.
- Implementar tentativas limitadas de correção.
- Preservar os dados confirmados pelo usuário.

Quando o modelo não suportar saída estruturada nativa, utilizar validação posterior com mecanismos como Pydantic.

Não considerar uma resposta JSON válida apenas porque o modelo afirmou que produziu JSON.

## 12. Testes obrigatórios

Implementar testes para:

- Início de planejamento.
- Atualização da representação estruturada.
- Identificação de lacunas.
- Preservação do contexto.
- Identificação de inconsistências.
- Consolidação de informações.
- Geração de documentos.
- Validação de conteúdo estruturado.
- Revisão individual de documentos.
- Preservação de decisões aprovadas.
- Consistência entre artefatos.
- Exportação ZIP.
- Ausência de credenciais na exportação.

## 13. Critérios de conclusão

A funcionalidade estará concluída quando:

- O usuário conseguir iniciar um planejamento.
- O chatbot conduzir a conversa progressivamente.
- Os dados forem organizados em estrutura própria.
- Lacunas e inconsistências forem identificadas.
- O sistema auxiliar nas decisões técnicas.
- Os documentos forem gerados a partir do planejamento consolidado.
- O Harness for coerente e adaptável.
- O usuário puder revisar e aprovar os documentos.
- Os artefatos puderem ser exportados.
- Os testes relevantes estiverem aprovados.

## 14. Restrições

Não:

- Implementar o projeto do usuário.
- Executar agentes externos.
- Controlar ambientes de desenvolvimento.
- Gerar Harness sem considerar as informações consolidadas.
- Tratar sugestões como decisões aprovadas.
- Exigir formulários extensos como fluxo padrão.
- Gerar documentos incompatíveis entre si.
- Aprovar documentos sem manifestação do usuário.