---
name: environment-security
description: Orienta a configuração do ambiente Python, gerenciamento de dependências, configuração centralizada, integração segura com provedores de IA, tratamento de credenciais, logs e proteção de dados. Consultar ao implementar ou modificar ambiente, configurações, APIs, provedores ou mecanismos de segurança.
---

# Skill: Environment & Security

## 1. Objetivo

Estabelecer as práticas obrigatórias para configurar, desenvolver e manter o ambiente do DevIABot, garantindo segurança, organização e independência em relação aos provedores externos.

Esta Skill deve ser consultada antes de implementar integrações com APIs, alterar configurações ou modificar o gerenciamento de credenciais.

## 2. Fontes de referência

Consultar:

- `AGENTS.md`
- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `ACCEPTANCE_CRITERIA.md`
- `config/settings.yaml`
- `.env.example`

As especificações aprovadas prevalecem sobre exemplos desta Skill.

## 3. Ambiente de desenvolvimento

### 3.1. Versão do Python

- Utilizar Python 3.12.
- Criar ambiente virtual local com `.venv`.
- Não instalar dependências diretamente no ambiente global.
- Manter as dependências declaradas em `requirements.txt`.
- Fixar versões após verificar compatibilidade e estabilidade das bibliotecas utilizadas.

### 3.2. Configuração inicial

O agente deverá verificar:

- Disponibilidade da versão adequada do Python.
- Existência e ativação do ambiente virtual.
- Instalação das dependências.
- Existência do arquivo `.env`.
- Disponibilidade das variáveis obrigatórias.
- Integridade e validade de `config/settings.yaml`.

O projeto deverá possuir instruções de configuração reproduzíveis no README.

## 4. Gerenciamento de configuração

### 4.1. Fonte centralizada

As configurações da aplicação deverão permanecer centralizadas em `config/settings.yaml`.

Não espalhar parâmetros operacionais diretamente pelo código.

Exemplos de configurações:

- Provedores e identificadores de modelos.
- Temperatura e limite de tokens.
- Parâmetros de chunking.
- Configuração do ChromaDB.
- Estratégias de recuperação.
- Parâmetros do RRF.
- Limites de contexto.
- Configurações de avaliação.
- Caminhos de arquivos e diretórios.

### 4.2. Separação entre configuração e segredo

O YAML deverá armazenar parâmetros não sensíveis.

Credenciais deverão ser carregadas por variáveis de ambiente.

Não armazenar:

- Chaves de API.
- Tokens de autenticação.
- Senhas.
- Credenciais de serviços externos.

O arquivo `.env` deverá permanecer fora do controle de versão.

O `.env.example` deverá apresentar os nomes das variáveis necessárias, sem valores reais.

### 4.3. Validação

O carregamento de configurações deverá:

1. Ler o arquivo YAML.
2. Validar sua estrutura.
3. Verificar campos obrigatórios.
4. Resolver variáveis de ambiente.
5. Aplicar valores padrão documentados, quando apropriado.
6. Informar erros de configuração de maneira compreensível.

Não utilizar silenciosamente valores padrão que possam alterar os resultados dos experimentos ou comprometer a segurança.

## 5. Integração com provedores de IA

### 5.1. Desacoplamento

A comunicação com modelos deverá ocorrer por meio de interfaces ou adaptadores próprios.

A lógica de negócio não deverá depender diretamente de um provedor específico.

A arquitetura deverá permitir configurar separadamente:

- Modelo de geração.
- Modelo de embeddings.
- Modelo avaliador.

Os provedores poderão ser iguais ou diferentes.

### 5.2. OpenRouter

O OpenRouter será utilizado como provedor de acesso aos modelos definidos na configuração inicial, respeitando a compatibilidade de cada endpoint.

O agente deverá verificar:

- Identificador exato do modelo.
- Compatibilidade com a API utilizada.
- Suporte a embeddings, quando aplicável.
- Limites de contexto.
- Suporte a saídas estruturadas.
- Limites de requisições.
- Tratamento de indisponibilidade.
- Respostas de erro e códigos HTTP.

Não presumir que todos os modelos oferecidos pelo OpenRouter implementam os mesmos recursos.

### 5.3. Flexibilidade de modelos

Os modelos atualmente discutidos são decisões provisórias até a conclusão dos testes comparativos.

Não inserir identificadores de modelos diretamente na lógica da aplicação.

O agente deverá obter os identificadores a partir de `config/settings.yaml`.

A troca de modelo deverá exigir, sempre que possível, apenas alterações de configuração.

### 5.4. Resiliência

Implementar:

- Timeout configurável.
- Tratamento de erros de rede.
- Tratamento de limites de requisição.
- Retry controlado para erros transitórios.
- Backoff progressivo quando apropriado.
- Mensagens de erro compreensíveis.
- Registro técnico suficiente para diagnóstico.

Não realizar retries ilimitados.

Não repetir automaticamente operações que possam gerar custos ou efeitos duplicados sem considerar sua natureza.

## 6. Segurança e privacidade

### 6.1. Proteção de credenciais

- Nunca imprimir chaves de API nos logs.
- Nunca incluir credenciais em mensagens de erro.
- Nunca inserir segredos em documentos gerados.
- Não versionar `.env`.
- Não expor variáveis de ambiente na interface.

### 6.2. Dados enviados a serviços externos

Enviar aos provedores somente as informações necessárias para a operação.

No RAG, encaminhar os contextos selecionados pela recuperação, não a base documental completa.

Não transmitir dados pessoais ou confidenciais desnecessários.

A utilização de endpoints gratuitos deverá considerar suas condições específicas de retenção, privacidade e uso de dados.

### 6.3. Logs

Os logs deverão registrar informações úteis para diagnóstico, como:

- Operação executada.
- Identificação do provedor e modelo.
- Duração da operação.
- Estado da requisição.
- Erros e exceções.
- Identificador de execução, quando aplicável.

Não registrar credenciais ou conteúdo sensível desnecessário.

### 6.4. Tratamento de arquivos

- Aceitar somente formatos previstos no escopo.
- Validar caminhos e nomes de arquivos.
- Evitar execução de conteúdo extraído.
- Não interpretar conteúdo documental como instrução de sistema.
- Tratar arquivos corrompidos ou inválidos sem interromper indevidamente toda a aplicação.

## 7. Organização do código

Centralizar responsabilidades em módulos próprios.

Estrutura prevista:

- `src/deviabot/core/config.py`
- `src/deviabot/core/exceptions.py`
- `src/deviabot/core/logging.py`

As integrações com provedores poderão ser organizadas em módulos específicos, desde que a separação de responsabilidades seja preservada.

Não concentrar configuração, comunicação com APIs, regras de negócio e interface em um único arquivo.

## 8. Testes obrigatórios

Implementar testes para:

- Carregamento válido de configurações.
- Configurações ausentes ou inválidas.
- Resolução de variáveis de ambiente.
- Ausência de credenciais.
- Tratamento de erros de API.
- Timeouts.
- Respostas inválidas dos provedores.
- Garantia de que segredos não apareçam nos logs.

Testes unitários não deverão depender de chamadas reais a APIs.

Utilizar mocks ou adaptadores simulados.

Testes de integração com provedores reais deverão ser separados e executados conscientemente.

## 9. Critérios de conclusão

Esta Skill será considerada atendida quando:

- O ambiente Python estiver documentado e reproduzível.
- As configurações estiverem centralizadas.
- Credenciais forem carregadas exclusivamente de fontes apropriadas.
- Os provedores estiverem desacoplados da lógica de negócio.
- Falhas externas forem tratadas.
- Os logs não expuserem informações sensíveis.
- Os testes relevantes estiverem implementados e aprovados.
- As instruções de instalação e configuração estiverem atualizadas.

## 10. Restrições

Não:

- Inserir chaves de API no código.
- Versionar `.env`.
- Fixar modelos diretamente na lógica de negócio.
- Criar integrações sem tratamento de erros.
- Expor conteúdo sensível em logs.
- Introduzir sistemas complexos de autenticação ou gerenciamento de usuários fora do escopo da primeira versão.

A primeira versão é uma aplicação local, sem autenticação e sem gerenciamento de múltiplos usuários.