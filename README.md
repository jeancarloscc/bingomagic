# 🎲 BingoMagic

<div align="center">
  <img src="docs/banner.png" alt="BingoMagic - Aplicação para Bingo" style="max-width: 100%;">
  <br>
  <b>Aplicação web para geração de cartelas de bingo, sorteios e listas de prêmios profissionais.</b>
</div>

![GitHub repo size](https://img.shields.io/github/repo-size/jeancarloscc/bingomagic?style=for-the-badge)
![GitHub language count](https://img.shields.io/github/languages/count/jeancarloscc/bingomagic?style=for-the-badge)
![GitHub forks](https://img.shields.io/github/forks/jeancarloscc/bingomagic?style=for-the-badge)
![GitHub open issues](https://img.shields.io/github/issues/jeancarloscc/bingomagic?style=for-the-badge)
![GitHub open pull requests](https://img.shields.io/github/issues-pr/jeancarloscc/bingomagic?style=for-the-badge)
[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.51+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ⚡ Início Rápido

> Aplicação web completa para geração de cartelas de bingo, gerenciamento de sorteios e criação de listas de prêmios profissionais. Desenvolvida com Python e Streamlit, oferece interface intuitiva para organização de eventos de bingo.

### Principais Recursos
- 🎴 **Geração de Cartelas**: Crie cartelas com moldes padrão ou personalizados
- 🎲 **Sorteio Interativo**: Sistema completo de sorteio com histórico
- 🏆 **Lista de Prêmios**: Gere PDFs profissionais de listas de prêmios
- 🎨 **Personalização Total**: Upload de moldes próprios com detecção automática
- 📱 **Interface Moderna**: Design responsivo e fácil de usar
- 📄 **Múltiplos Formatos**: Export em PNG, PDF e JSON

---

## 💻 Pré-requisitos

- Python 3.12 ou superior
- pip ou Poetry (gerenciador de pacotes)
- Windows, Linux ou Mac

---

## 🚀 Instalação

### Usando Poetry (recomendado)
```bash
# Clone o repositório
git clone https://github.com/jeancarloscc/bingomagic.git
cd bingomagic

# Instale as dependências
poetry install

# Execute a aplicação
poetry run streamlit run src/bingomagic/app.py
```

### Usando pip
```bash
# Clone o repositório
git clone https://github.com/jeancarloscc/bingomagic.git
cd bingomagic

# Instale as dependências
pip install streamlit pillow opencv-python numpy

# Execute a aplicação
streamlit run src/bingomagic/app.py
```

A aplicação abrirá automaticamente em `http://localhost:8501`

---

## 🎯 Funcionalidades

### 1️⃣ Gerar Cartelas Padrão
- Gera cartelas usando o molde padrão incluído no projeto
- Escolha a quantidade (1-50 cartelas)
- Download instantâneo em PNG

### 2️⃣ Molde Personalizado
- Upload de moldes (PNG/JPG)
- Suporte para 24 quadrados (centro FREE) ou 25 quadrados
- Três modos de configuração: Clique Interativo, Detecção Automática, Grade Manual
- Preview em tempo real
- Export em PNG e JSON

### 3️⃣ Lista de Prêmios 🏆
- Adicione prêmios com tipo e descrição
- Gerenciamento completo (adicionar, remover, reordenar)
- Geração de PDF profissional (6 cartões por página A4)
- Preview antes de imprimir

### 4️⃣ Sorteio Interativo
- Registro manual de números sorteados
- Validação automática (1-75)
- Histórico completo
- Visualização organizada
- Função de reiniciar sorteio

---

## 📁 Estrutura do Projeto
```
bingomagic/
├── src/
│   └── bingomagic/
│       ├── core/                    # Lógica de negócio
│       │   ├── bingo_generator.py   # Gerador de cartelas
│       │   ├── bingo_draw.py        # Gerenciador de sorteio
│       │   └── premio_manager.py    # Gerenciador de prêmios
│       ├── adapters/                # Adaptadores externos
│       │   ├── image_generator.py   # Geração de imagens
│       │   ├── molde_personalizado.py
│       │   ├── configurador_interativo.py
│       │   └── premio_card_generator.py
│       ├── assets/
│       │   ├── fonts/               # Fontes
│       │   └── moldes/              # Moldes padrão
│       ├── __init__.py
│       └── app.py                   # Aplicação Streamlit
├── tests/
│   ├── test_premio_manager.py       # Testes unitários
│   └── gerar_exemplo_premios.py     # Script de exemplo
├── .gitignore
├── pyproject.toml                   # Dependências
├── poetry.lock
└── README.md
```

---

## 🏗️ Arquitetura
O projeto segue os princípios da **Clean Architecture**:
- **Core**: Lógica de negócio independente
- **Adapters**: Interfaces com bibliotecas externas (Pillow, OpenCV, Streamlit)
- **Assets**: Recursos estáticos (fontes, moldes)

---

## 🛠️ Tecnologias
| Tecnologia      | Versão | Uso                                    |
|-----------------|--------|----------------------------------------|
| Python          | 3.12+  | Linguagem principal                    |
| Streamlit       | 1.51+  | Interface web interativa               |
| Pillow (PIL)    | 12.0+  | Manipulação de imagens e geração de PDF|
| OpenCV          | 4.8+   | Detecção automática de quadrados       |
| NumPy           | 1.24+  | Operações numéricas                    |

---

## 📚 Documentação Adicional

### Tipos de Bingo Suportados
- 24 quadrados: Cartela tradicional com centro FREE (vazio)
- 25 quadrados: Todos os quadrados preenchidos com números

### Distribuição de Números
- B: 1-15 (5 números)
- I: 16-30 (5 números)
- N: 31-45 (4 ou 5 números)
- G: 46-60 (5 números)
- O: 61-75 (5 números)

### Requisitos de Moldes Personalizados
- Formato: PNG ou JPG
- Resolução: Mínimo 800×800px (recomendado 1200×1200px)
- Contraste: Quadrados claros em fundo escuro (ou vice-versa)
- Bordas: Bem definidas e contínuas
- Qualidade: Sem distorções ou ruído

---

## 🧪 Testes
```bash
# Teste do gerenciador de prêmios
python tests/test_premio_manager.py

# Gerar PDF de exemplo
python tests/gerar_exemplo_premios.py
```

---

## 🤝 Contribuindo
Contribuições são bem-vindas! Siga estas etapas:
1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

### Diretrizes de Contribuição
- Siga o padrão de código existente
- Adicione testes para novas funcionalidades
- Atualize a documentação quando necessário
- Descreva claramente as mudanças no PR

---

## 📝 Licença
Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 👤 Autor
**Jean Carlos**
- Email: jeancc.costa@gmail.com
- GitHub: [@jeancarloscc](https://github.com/jeancarloscc)

---

## 🙏 Agradecimentos
- [Streamlit](https://streamlit.io/) pela incrível framework
- [Pillow](https://python-pillow.org/) pela manipulação de imagens
- [OpenCV](https://opencv.org/) pela detecção de objetos
- Comunidade Python pela inspiração

---

## 🔮 Roadmap
- [ ] Sistema de salvamento de configurações
- [ ] Exportação de cartelas em PDF
- [ ] Templates de moldes pré-definidos
- [ ] Suporte para múltiplos idiomas
- [ ] API REST para integração
- [ ] Modo escuro
- [ ] Histórico de eventos
- [ ] Estatísticas de sorteios

---

## 🐛 Reportar Bugs
Encontrou um bug? Abra uma [issue](https://github.com/jeancarloscc/bingomagic/issues) com:
- Descrição detalhada do problema
- Passos para reproduzir
- Screenshots (se aplicável)
- Informações do ambiente (SO, versão Python, etc.)

---

## 💡 Suporte
Se você gostou do projeto:
- ⭐ Dê uma estrela no repositório
- 🐛 Reporte bugs
- 💡 Sugira novas funcionalidades
- 🔀 Contribua com código

---

<div align="center">
  <p>Feito com ❤️ por Jean Carlos</p>
  <p>⭐ Se este projeto te ajudou, considere dar uma estrela!</p>
  <a href="#-bingomagic">⬆ Voltar ao topo</a>
</div>

