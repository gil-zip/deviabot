"""Reusable Portuguese templates for the seven Harness artifacts."""

from deviabot.orchestration.planning_models import PlanningItem, ProjectPlan


def _format_items(items: list[PlanningItem], empty_msg: str) -> str:
    active = [i for i in items if i.status != "discarded"]
    if not active:
        return f"- *Pendência:* {empty_msg}"
    lines = []
    for item in active:
        tag = "Confirmado pelo usuário" if item.status == "confirmed" else (
            "Informado pelo usuário" if item.status == "user_provided" else f"Sugestão ({item.status})"
        )
        importance = "essencial" if item.essential else "opcional"
        rationale = f" — Justificativa: {item.rationale}" if item.rationale else ""
        lines.append(f"- [{tag}; {importance}] {item.content}{rationale}")
    return "\n".join(lines)


def _collect_pending(plan: ProjectPlan) -> list[str]:
    pending: list[str] = []
    if not plan.non_functional_requirements:
        pending.append("Requisitos não funcionais não detalhados.")
    if not plan.scope_out:
        pending.append("Itens explicitamente fora de escopo não definidos.")
    if not plan.risks:
        pending.append("Riscos técnicos ou operacionais não mapeados.")
    if plan.has_pending_suggestions():
        pending.append("Existem sugestões pendentes de confirmação explícita.")
    return pending


def render_project_spec(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render PROJECT_SPEC.md from a confirmed ProjectPlan."""
    pending = _collect_pending(plan)
    content = (
        f"# Especificação do Projeto — {plan.name or 'Projeto'}\n\n"
        f"## 1. Visão Geral\n"
        f"{plan.description or '*Pendência: descrição geral não informada.*'}\n\n"
        f"## 2. Problema Abordado\n"
        f"{plan.problem_statement or '*Pendência: problema não detalhado.*'}\n\n"
        f"## 3. Público-Alvo\n"
        f"{plan.target_audience or '*Pendência: público-alvo não informado.*'}\n\n"
        f"## 4. Objetivos\n"
        f"{_format_items(plan.objectives, 'Objetivos não definidos.')}\n\n"
        f"## 5. Escopo\n"
        f"### 5.1. Incluído no Escopo\n"
        f"{_format_items(plan.scope_in, 'Escopo incluído não detalhado.')}\n\n"
        f"### 5.2. Fora de Escopo\n"
        f"{_format_items(plan.scope_out, 'Exclusões de escopo não definidas.')}\n\n"
        f"## 6. Restrições\n"
        f"{_format_items(plan.constraints, 'Restrições não informadas.')}\n"
    )
    return content, pending


def render_requirements(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render REQUIREMENTS.md with numbered functional and non-functional requirements."""
    pending: list[str] = []
    rf_lines = []
    active_rf = [i for i in plan.functional_requirements if i.status != "discarded"]
    if not active_rf:
        rf_lines.append("- *Pendência:* Nenhum requisito funcional informado.")
        pending.append("Requisitos funcionais ausentes.")
    else:
        for idx, item in enumerate(active_rf, start=1):
            importance = "essencial" if item.essential else "opcional"
            rf_lines.append(f"- **RF-{idx:02d}** [{item.status}; {importance}]: {item.content}")

    rnf_lines = []
    active_rnf = [i for i in plan.non_functional_requirements if i.status != "discarded"]
    if not active_rnf:
        rnf_lines.append("- *Pendência:* Requisitos não funcionais não definidos.")
        pending.append("Requisitos não funcionais não definidos.")
    else:
        for idx, item in enumerate(active_rnf, start=1):
            importance = "essencial" if item.essential else "opcional"
            rnf_lines.append(f"- **RNF-{idx:02d}** [{item.status}; {importance}]: {item.content}")

    content = (
        f"# Requisitos — {plan.name or 'Projeto'}\n\n"
        f"## 1. Requisitos Funcionais\n"
        + "\n".join(rf_lines)
        + "\n\n## 2. Requisitos Não Funcionais\n"
        + "\n".join(rnf_lines)
        + "\n"
    )
    return content, pending


def render_architecture(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render ARCHITECTURE.md with components, technologies, and decisions."""
    pending: list[str] = []
    if not plan.architecture_decisions:
        pending.append("Decisões arquiteturais não detalhadas.")
    if not plan.technologies:
        pending.append("Tecnologias não definidas.")

    content = (
        f"# Arquitetura — {plan.name or 'Projeto'}\n\n"
        f"## 1. Decisões Arquiteturais\n"
        f"{_format_items(plan.architecture_decisions, 'Decisões arquiteturais pendentes.')}\n\n"
        f"## 2. Tecnologias Previstas\n"
        f"{_format_items(plan.technologies, 'Tecnologias pendentes.')}\n\n"
        f"## 3. Restrições Técnicas\n"
        f"{_format_items(plan.constraints, 'Sem restrições técnicas registradas.')}\n\n"
        f"## 4. Riscos Identificados\n"
        f"{_format_items(plan.risks, 'Riscos não mapeados.')}\n"
    )
    return content, pending


def render_acceptance_criteria(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render ACCEPTANCE_CRITERIA.md linked to requirements."""
    pending: list[str] = []
    active_rf = [i for i in plan.functional_requirements if i.status != "discarded"]
    rows = ["| ID | Requisito Associado | Critério Verificável |", "|---|---|---|"]
    if not active_rf:
        pending.append("Sem requisitos funcionais para associar critérios.")
        rows.append("| AC-01 | *Pendência* | Definir requisitos antes de validar critérios. |")
    else:
        for idx, item in enumerate(active_rf, start=1):
            criterion = _acceptance_condition(item.content)
            if criterion is None:
                criterion = "Esclarecer entradas, resultado esperado e condição de sucesso com o usuário."
                pending.append(f"RF-{idx:02d}: critério requer esclarecimento; requisito insuficientemente detalhado.")
            rows.append(f"| AC-{idx:02d} | RF-{idx:02d} | {criterion} |")

    content = (
        f"# Critérios de Aceitação — {plan.name or 'Projeto'}\n\n"
        + "\n".join(rows)
        + "\n"
    )
    return content, pending


def _acceptance_condition(requirement: str) -> str | None:
    """Derive a verifiable condition only for requirements with observable detail."""
    text = requirement.strip().rstrip(".")
    lowered = text.casefold()
    patterns = (
        ("indexar", "O usuário fornece {object}; o sistema conclui a indexação e permite recuperar ao menos um segmento desse conteúdo."),
        ("buscar", "O usuário informa {object}; o sistema retorna resultados correspondentes à consulta e apresenta seus identificadores ou fontes."),
        ("pesquisar", "O usuário informa {object}; o sistema retorna resultados correspondentes à consulta e apresenta seus identificadores ou fontes."),
        ("responder", "Dada {object}, o sistema apresenta uma resposta relacionada e, quando disponíveis, as fontes utilizadas."),
        ("exportar", "Ao solicitar a exportação de {object}, o sistema gera o arquivo no formato definido e inclui somente os itens selecionados."),
        ("permitir", "O usuário consegue {object}; a alteração fica visível após a ação e não altera outros itens não selecionados."),
        ("gerar", "Ao solicitar {object}, o sistema produz o artefato e permite visualizar seu conteúdo."),
        ("salvar", "Após {object}, o dado permanece disponível na sessão e pode ser recuperado pelo fluxo correspondente."),
    )
    for verb, template in patterns:
        if lowered.startswith(verb + " "):
            object_text = text[len(verb):].strip()
            if len(object_text.split()) < 2:
                return None
            return template.format(object=object_text)
    return None


def render_agents(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render AGENTS.md with permanent instructions for external coding agents."""
    pending = _collect_pending(plan)
    content = (
        f"# AGENTS.md — {plan.name or 'Projeto'}\n\n"
        f"## 1. Contexto\n"
        f"{plan.description or plan.problem_statement or '*Pendência: contexto não informado.*'}\n\n"
        f"## 2. Regras de Implementação\n"
        f"- Seguir estritamente `PROJECT_SPEC.md`, `REQUIREMENTS.md` e `ARCHITECTURE.md`.\n"
        f"- Não inventar requisitos ou decisões não aprovadas pelo usuário.\n"
        f"- Implementar testes automatizados para cada requisito em `ACCEPTANCE_CRITERIA.md`.\n\n"
        f"## 3. Restrições\n"
        f"{_format_items(plan.constraints, 'Nenhuma restrição registrada.')}\n"
    )
    return content, pending


def render_bootstrap_prompt(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render BOOTSTRAP_PROMPT.md to guide the external agent at project start."""
    pending: list[str] = []
    content = (
        f"# BOOTSTRAP_PROMPT.md — {plan.name or 'Projeto'}\n\n"
        f"## Objetivo\n"
        f"Iniciar a implementação incremental de **{plan.name or 'Projeto'}**.\n\n"
        f"## Documentos Obrigatórios\n"
        f"Antes de codificar, leia:\n"
        f"- `AGENTS.md`\n"
        f"- `PROJECT_SPEC.md`\n"
        f"- `REQUIREMENTS.md`\n"
        f"- `ARCHITECTURE.md`\n"
        f"- `ACCEPTANCE_CRITERIA.md`\n"
        f"- `IMPLEMENTATION_PLAN.md`\n\n"
        f"## Regra Inicial\n"
        f"Execute uma etapa por vez, valide com testes e não avance com falhas críticas.\n"
    )
    return content, pending


def render_implementation_plan(plan: ProjectPlan) -> tuple[str, list[str]]:
    """Render IMPLEMENTATION_PLAN.md with stages, priorities, and deliverables."""
    pending: list[str] = []
    active_rf = [i for i in plan.functional_requirements if i.status != "discarded"]
    steps = ["1. **Etapa 1 — Fundação:** preparar ambiente e estrutura conforme as restrições confirmadas."]
    if plan.architecture_decisions or plan.technologies:
        steps.append("2. **Etapa 2 — Base técnica:** implementar as decisões arquiteturais e tecnologias registradas em `ARCHITECTURE.md`.")
    else:
        steps.append("2. **Etapa 2 — Base técnica:** esclarecer arquitetura e tecnologias antes de implementá-las.")
        pending.append("Arquitetura/tecnologias precisam ser esclarecidas para detalhar a base técnica.")
    steps.append("3. **Etapa 3 — Funcionalidades:** implementar requisitos priorizados e seus critérios associados.")
    if active_rf:
        for idx, item in enumerate(active_rf, start=1):
            steps.append(f"   - Entregável RF-{idx:02d}: {item.content}")
    else:
        pending.append("Requisitos funcionais ausentes para detalhar entregáveis.")
    steps.append("4. **Etapa 4 — Validação:** verificar cada requisito com o AC correspondente e respeitar as restrições confirmadas.")

    content = (
        f"# Plano de Implementação — {plan.name or 'Projeto'}\n\n"
        + "\n".join(steps)
        + "\n"
    )
    return content, pending


TEMPLATE_RENDERERS = {
    "PROJECT_SPEC.md": ("Especificação do Projeto", render_project_spec),
    "REQUIREMENTS.md": ("Requisitos", render_requirements),
    "ARCHITECTURE.md": ("Arquitetura", render_architecture),
    "ACCEPTANCE_CRITERIA.md": ("Critérios de Aceitação", render_acceptance_criteria),
    "AGENTS.md": ("Instruções para Agentes (AGENTS.md)", render_agents),
    "BOOTSTRAP_PROMPT.md": ("Prompt Inicial (BOOTSTRAP_PROMPT.md)", render_bootstrap_prompt),
    "IMPLEMENTATION_PLAN.md": ("Plano de Implementação", render_implementation_plan),
}
