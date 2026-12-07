# Skills do DevIABot

Este diretório reúne as Skills utilizadas pelo agente externo de programação durante o desenvolvimento e a manutenção do DevIABot.

As Skills complementam as instruções gerais de `AGENTS.md`. Cada uma descreve procedimentos, restrições e critérios específicos de uma área do projeto.

## Skills disponíveis

| Skill | Responsabilidade |
|---|---|
| `environment-security` | Ambiente Python, configuração, provedores, credenciais e segurança |
| `pdf-ingestion-indexing` | Ingestão de PDFs, extração, chunking, embeddings e indexação |
| `hybrid-retrieval-generation` | Recuperação lexical e vetorial, RRF, geração e rastreabilidade |
| `project-planning-harness` | Planejamento conversacional, estruturação de projetos e geração de Harness |
| `evaluation-reports` | Avaliação RAGAS, experimentos controlados e relatórios |
| `documentation` | Organização, criação, atualização e validação da documentação |

## Como utilizar

Antes de executar uma tarefa, o agente deverá:

1. Consultar `AGENTS.md` e identificar as instruções gerais aplicáveis.
2. Consultar as especificações técnicas relacionadas à tarefa.
3. Identificar a Skill correspondente.
4. Ler integralmente o `SKILL.md` da Skill selecionada.
5. Aplicar as instruções durante a implementação.
6. Executar os testes e as verificações pertinentes.
7. Atualizar a documentação quando houver mudanças em comportamento, configuração, arquitetura ou procedimentos.

Quando uma tarefa envolver mais de uma área, o agente deverá consultar todas as Skills relevantes. Por exemplo, a implementação da ingestão de PDFs poderá exigir tanto `environment-security` quanto `pdf-ingestion-indexing`.

## Hierarquia de referência

Em caso de divergência, o agente deverá respeitar a seguinte ordem:

1. Instruções gerais de `AGENTS.md`.
2. Especificações aprovadas em `docs/specs/`.
3. Critérios de aceitação em `ACCEPTANCE_CRITERIA.md`.
4. Instruções específicas das Skills.
5. Decisões técnicas documentadas durante a implementação.

Uma Skill não poderá alterar silenciosamente requisitos definidos nas especificações. Caso identifique uma inconsistência, deverá registrá-la e propor uma solução antes de modificar o comportamento previsto.

## Princípios gerais

- Priorizar simplicidade, modularidade e manutenibilidade.
- Evitar dependências e abstrações desnecessárias.
- Preservar a separação de responsabilidades.
- Centralizar configurações.
- Não inserir credenciais no código ou em arquivos versionados.
- Implementar testes para os comportamentos relevantes.
- Não considerar uma funcionalidade concluída apenas porque o código foi escrito.
- Registrar limitações, decisões e alterações relevantes.

As Skills orientam o agente de programação. Elas não são funcionalidades executadas diretamente pelo chatbot DevIABot.