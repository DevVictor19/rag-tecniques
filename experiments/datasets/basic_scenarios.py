from typing import TypedDict


class DatasetItem(TypedDict):
    input: str
    expected_output: str


DATA_SET: list[DatasetItem] = [
    {
        "input": "Quais foram as principais atividades de Antônio Victor Borges na Nomos?",
        "expected_output": "Atuação como Desenvolvedor Backend Pleno desde setembro de 2025. Trabalhou na criação de produtos e serviços, otimização de APIs e bancos de dados, desenvolvimento de soluções com LLMs e sistemas de notificações para ativação e reengajamento de usuários. Também realizou code reviews e testes unitários.",
    },
    {
        "input": "Quais atividades Antônio Victor Borges desenvolveu na CarameloAI?",
        "expected_output": "Trabalhou com IA generativa, desenvolvimento de chatbots inteligentes, agentes de IA e automação de processos. Implementou arquiteturas RAG, processamento de conhecimento com embeddings e integração com bancos de dados vetoriais.",
    },
    {
        "input": "Quais funcionalidades Antônio Victor Borges desenvolveu na plataforma educacional do INAESP?",
        "expected_output": "Desenvolveu funcionalidades de gerenciamento de cursos, matrículas, suporte, acompanhamento de desempenho, materiais didáticos, mentorias, videoaulas e avaliações, abrangendo os ambientes administrativo, docente e discente.",
    },
    {
        "input": "Quais tecnologias Antônio Victor Borges utiliza no desenvolvimento de sistemas RAG?",
        "expected_output": "Possui experiência com RAG, embeddings, bancos de dados vetoriais, Qdrant, LangChain e LangGraph.",
    },
    {
        "input": "Quais linguagens de programação Antônio Victor Borges conhece?",
        "expected_output": "TypeScript, JavaScript e Golang.",
    },
    {
        "input": "Quais bancos de dados Antônio Victor Borges possui experiência utilizando?",
        "expected_output": "PostgreSQL, MySQL, MongoDB, Redis e FirebirdSQL.",
    },
    {
        "input": "Quais conceitos e padrões de arquitetura de software Antônio Victor Borges conhece?",
        "expected_output": "Clean Architecture, microsserviços, sistemas distribuídos, arquiteturas orientadas a eventos e processamento assíncrono.",
    },
    {
        "input": "Quais tecnologias de infraestrutura e DevOps Antônio Victor Borges já utilizou?",
        "expected_output": "AWS, Docker, Kubernetes e ArgoCD.",
    },
    {
        "input": "Qual é a formação acadêmica de Antônio Victor Borges?",
        "expected_output": "Bacharelado em Sistemas de Informação pela UNINASSAU, concluído em dezembro de 2025.",
    },
    {
        "input": "Qual é o nível de proficiência em inglês de Antônio Victor Borges?",
        "expected_output": "Inglês nível B2.",
    },
]
