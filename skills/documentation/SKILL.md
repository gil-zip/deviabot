---
name: documentation
description: Orienta a criação, atualização e manutenção da documentação técnica do DevIABot, garantindo consistência entre especificações, código, configurações, testes e instruções de uso. Consultar ao criar ou modificar documentação ou alterar comportamentos documentados.
---

# Skill: Documentation

## 1. Objetivo

Estabelecer padrões para criação e manutenção da documentação do DevIABot.

A documentação deverá permitir compreender o propósito do sistema, configurar o ambiente, utilizar suas funcionalidades, entender sua arquitetura e manter o projeto.

## 2. Fontes de referência

Consultar:

- `AGENTS.md`
- `README.md`
- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `docs/specs/spec_evaluation.md`
- `ACCEPTANCE_CRITERIA.md`
- `skills/README.md`
- `manifest.yaml`

## 3. Hierarquia documental

Manter a seguinte separação:

### 3.1. Documentos de produto

`docs/specs/project_spec.md`

Define visão, objetivos, público-alvo, escopo, requisitos e funcionalidades.

### 3.2. Especificação do RAG

`docs/specs/rag_spec.md`

Define o pipeline documental, recuperação, geração, rastreabilidade e integração técnica do RAG.

### 3.3. Especificação de avaliação

`docs/specs/spec_evaluation.md`

Define métricas, dataset, experimentos, condições de comparação e relatórios.

### 3.4. Critérios de aceitação

`ACCEPTANCE_CRITERIA.md`

Define as condições verificáveis para considerar o projeto funcionalmente concluído.

### 3.5. Instruções de desenvolvimento

`AGENTS.md`, `BOOTSTRAP_PROMPT.md` e `skills/`

Orientam o agente externo responsável pela implementação.

### 3.6. Documentação de utilização

`README.md`

Apresenta o projeto, instalação, configuração, execução, testes e utilização.

### 3.7. Documentação de avaliação

`docs/evaluation/README.md`

Orienta a organização do dataset e a execução dos experimentos.

Não duplicar integralmente requisitos em vários documentos. Manter cada informação em sua fonte principal e utilizar referências cruzadas.

## 4. Padrões de escrita

A documentação deverá:

- Ser escrita em português brasileiro, salvo identificadores técnicos e termos convencionais.
- Utilizar linguagem clara e objetiva.
- Empregar terminologia consistente.
- Utilizar títulos hierárquicos.
- Explicar siglas na primeira ocorrência quando necessário.
- Diferenciar requisitos, decisões e sugestões.
- Incluir exemplos quando facilitarem a compreensão.
- Evitar afirmações sem sustentação.
- Evitar conteúdo desatualizado.

Os nomes de arquivos e identificadores técnicos deverão permanecer em sua forma exata.

## 5. Atualização de documentos

Sempre que uma alteração de código modificar comportamento, arquitetura, configuração ou procedimento:

1. Identificar os documentos impactados.
2. Atualizar a fonte documental correspondente.
3. Atualizar referências cruzadas.
4. Verificar se outros documentos passaram a apresentar informações contraditórias.
5. Atualizar exemplos e comandos.
6. Verificar se os critérios de aceitação continuam coerentes.

Não modificar silenciosamente requisitos aprovados.

Quando uma alteração representar mudança de escopo, apresentar a justificativa e solicitar validação antes de incorporá-la.

## 6. Consistência de caminhos e nomes

Utilizar os caminhos efetivamente adotados pelo projeto.

Os documentos aprovados utilizam os seguintes caminhos:

- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `docs/specs/spec_evaluation.md`
- `docs/evaluation/README.md`
- `data/evaluation/evaluation_dataset.json`

Preservar a grafia em minúsculas.

Não introduzir referências a arquivos inexistentes.

Quando um caminho for alterado, atualizar todas as referências pertinentes.

## 7. README

O README principal deverá apresentar:

- Nome e descrição do projeto.
- Objetivo.
- Funcionalidades.
- Arquitetura resumida.
- Tecnologias.
- Pré-requisitos.
- Instalação.
- Configuração de variáveis de ambiente.
- Execução local.
- Execução de testes.
- Organização de diretórios.
- Documentos de referência.
- Limitações conhecidas.

Os comandos documentados deverão ser testados sempre que possível.

Não documentar comandos hipotéticos como se já estivessem implementados.

## 8. Documentação de arquitetura

Quando necessário, documentar:

- Responsabilidades dos módulos.
- Fluxos de dados.
- Integrações.
- Dependências.
- Formatos de entrada e saída.
- Configurações.
- Tratamento de erros.
- Decisões arquiteturais.

Utilizar diagramas quando melhorarem a compreensão.

Os diagramas deverão representar a arquitetura implementada, não apenas uma arquitetura idealizada.

## 9. Documentação de configuração

Documentar:

- Nome da configuração.
- Finalidade.
- Tipo.
- Valor padrão.
- Obrigatoriedade.
- Possíveis valores.
- Efeito da alteração.

Não expor credenciais.

Manter `.env.example` atualizado.

## 10. Documentação de testes

Descrever:

- Como executar os testes.
- Quais módulos são cobertos.
- Quais testes exigem APIs externas.
- Quais testes utilizam mocks.
- Quais limitações existem.

Não afirmar que testes passaram sem executá-los.

## 11. Documentação das Skills

Cada Skill deverá:

- Possuir frontmatter com `name` e `description`.
- Ter um objetivo claro.
- Indicar suas fontes de referência.
- Definir procedimentos operacionais.
- Registrar restrições.
- Definir critérios de conclusão ou validação.

As Skills deverão ser específicas o suficiente para orientar o agente, evitando duplicar integralmente o conteúdo de `AGENTS.md`.

## 12. Versionamento e rastreabilidade

Mudanças relevantes na documentação deverão acompanhar as mudanças do código.

Quando uma decisão técnica for alterada, registrar:

- O que foi alterado.
- Por que foi alterado.
- Quais componentes são afetados.
- Quais documentos foram atualizados.
- Quais testes precisam ser executados.

Não criar histórico paralelo desnecessário se o Git já fornecer rastreabilidade suficiente.

## 13. Revisão documental

Antes de concluir uma alteração, verificar:

- Ortografia.
- Clareza.
- Consistência de termos.
- Caminhos de arquivos.
- Nomes de modelos.
- Configurações.
- Comandos.
- Referências cruzadas.
- Compatibilidade com o código.
- Compatibilidade com os critérios de aceitação.

## 14. Critérios de conclusão

A documentação estará adequada quando:

- Os documentos principais estiverem atualizados.
- Não houver referências importantes a caminhos inexistentes.
- Os procedimentos forem reproduzíveis.
- Os exemplos forem coerentes com a implementação.
- As decisões técnicas estiverem registradas.
- As especificações não contradisserem o comportamento implementado.
- As alterações relevantes estiverem refletidas na documentação.

## 15. Restrições

Não:

- Inventar funcionalidades.
- Documentar comandos não implementados como existentes.
- Modificar requisitos aprovados sem validação.
- Duplicar especificações sem necessidade.
- Deixar referências a caminhos antigos.
- Expor credenciais.
- Afirmar que uma validação foi realizada quando não foi.