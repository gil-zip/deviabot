# Limitações Conhecidas e Melhorias Futuras — DevIABot

**Versão:** 0.1.0  
**Data:** 2025-12-08  
**Etapa:** 8 — Integração e Validação Final

---

## 1. Limitações Conhecidas

### 1.1. Limitações Técnicas Reais

| ID | Limitação | Descrição | Impacto |
|---|---|---|---|
| LIM-01 | Modelos provisórios | Modelos marcados como provisional no manifest | Pode exigir troca |
| LIM-02 | Baseline RAGAS não executado | Infraestrutura pronta, execução pendente | Sem métricas reais |
| LIM-03 | Dataset sem revisão semântica | Validado estruturalmente apenas | Possíveis falsos positivos |
| LIM-04 | Sem persistência de conversas | Apenas streamlit_session | Contexto perdido no reload |
| LIM-05 | Apenas PDFs textuais | PyMuPDF sem OCR | Corpus limitado |
| LIM-06 | Chunking sem estrutura semântica | Parágrafos e tokens apenas | Perda de contexto hierárquico |
| LIM-07 | Query reformulation desabilitada | Flag false por padrão | Recuperação subótima |
| LIM-08 | Sem re-ranking | Apenas BM25 + embeddings + RRF | Ruído nos top-k |
| LIM-09 | Dependência OpenRouter | Sem fallback local | Bloqueio total se API cai |
| LIM-10 | Sem gestão de custos/rate limit | Sem circuit breaker | Custos inesperados |
| LIM-11 | Validação páginas limitada | Arrays separados no schema | Referências incorretas |
| LIM-12 | Sem auth/multi-user | Single-user por design | Não compartilhável |

### 1.2. Funcionalidades Incompletas

| ID | Funcionalidade | Estado |
|---|---|---|
| INC-01 | Experimentação RAGAS real | Pendente |
| INC-02 | Validação semântica dataset | Pendente |
| INC-03 | Testes usabilidade reais | Pendente |
| INC-04 | Dashboard avaliações | Parcial |

### 1.3. Validações Não Realizadas

- Pipeline ingestão corpus real
- Experimento RAGAS (3 estratégias × 30 casos)
- Inspeção relatórios HTML
- Teste carga Streamlit
- Cenários erro rede
- Vazamento segredos logs

### 1.4. Dependências Críticas

OpenRouter API, ChromaDB local, PyMuPDF, RAGAS 0.4.4 (langchain-community sunset)

### 1.5. Limitações Qualidade/Cobertura

56 testes (negócio), sem testes contrato, sem mutation testing, logs mínimos

### 1.6. Restrições Arquiteturais

Monolito modular, estado em memória, config estática, single-threaded Streamlit

---

## 2. Melhorias Futuras

### 2.1. Curto Prazo

IMP-01: Baseline RAGAS | IMP-02: Revisão dataset | IMP-03: Query reformulation | IMP-04: Cache embeddings | IMP-05: Circuit breaker | IMP-06: Dashboard avaliações | IMP-07: Logs JSON

### 2.2. Médio Prazo

IMP-08: Re-ranking cross-encoder | IMP-09: OCR | IMP-10: Chunking semântico | IMP-11: Embeddings local | IMP-12: Persistência sessão | IMP-13: Hot-reload config

### 2.3. Experiência

IMP-14: Streaming respostas | IMP-15: UI gerenciamento corpus | IMP-16: Modo explain | IMP-17: Templates customizáveis | IMP-18: Validação cruzada Harness

### 2.4. Fora de Escopo v1

EXT-01: Implementação automática | EXT-02: Controle VS Code | EXT-03: Busca internet | EXT-04: Ingestão arbitrária | EXT-05: Multi-user/auth | EXT-06: Fine-tuning | EXT-07: Multimodal | EXT-08: Multi-agentes

---

## 3. Rastreabilidade

| Data | Versão | Autor | Alteração |
|---|---|---|---|
| 2025-12-08 | 0.1.0 | Agente Etapa 8 | Criação inicial |

---

**Nota:** Estado técnico comprovado após 56 testes automatizados, instalação limpa, revisão erros/segurança/aceitação.
