# 🎲 BingoMagic

<div align="center">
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
- 🎴 **Geração de Cartelas**: Cartelas numeradas, simples ou com o seu próprio molde, em PDF com 4 por folha A4
- 🎟️ **Cartelas Vendidas**: Só as cartelas pagas entram na conferência do sorteio
- 🎲 **Sorteio para Telão**: Número atual em destaque, painel dos 75 números e aviso de ganhadores
- 🏆 **Lista de Prêmios**: Gere PDFs profissionais de listas de prêmios
- 🎨 **Personalização Total**: Upload de moldes próprios com detecção automática
- 📱 **Interface Moderna**: Design responsivo e fácil de usar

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

# Instale o projeto e as dependências
pip install -e .

# Execute a aplicação
streamlit run src/bingomagic/app.py
```

A aplicação abrirá automaticamente em `http://localhost:8501`. Rode o comando na pasta do projeto: é o `.streamlit/config.toml` dela que impede o acesso de outros aparelhos da rede (o app não tem senha).

---

## 🎯 Funcionalidades

### 1️⃣ Gerar Cartelas
- Desenha cartelas simples: título B I N G O, grade 5×5 e FREE no centro
- Escolha a quantidade (1-50 cartelas) e o tamanho da fonte dos números
- Cada cartela recebe um número (`Nº 0001`, `Nº 0002`…) que continua entre gerações
- Download de todas de uma vez em PDF (4 cartelas por folha A4, 300 DPI), com prévia da primeira
- As cartelas geradas ficam registradas em `cartelas.json` para a conferência no sorteio
- **Reimprimir cartelas**: gera de novo o PDF de cartelas já registradas, pelo Nº (até 50 por vez)
- **Limpar registro** apaga as cartelas geradas e vendidas, os números sorteados e os prêmios encerrados (use ao começar um evento novo)

### 2️⃣ Cartelas Vendidas
- Cadastre os Nº das cartelas pagas: um número, uma lista ou intervalos (`1-20, 25, 30`)
- Remova uma cartela cadastrada por engano
- Mostra quantas cartelas estão em jogo (ex.: `3 de 10`)
- **Só as cartelas vendidas são conferidas no sorteio**

### 3️⃣ Molde Personalizado
- Upload de moldes (PNG/JPG)
- Suporte para 24 quadrados (centro FREE) ou 25 quadrados
- Posição dos números por Detecção Automática ou Grade Manual (você ajusta as bordas da grade)
- Preview em tempo real
- Download em PDF, com 4 cartelas por folha A4
- O Nº da cartela é impresso no canto inferior direito e, se você marcar a opção, também em outro lugar (ex.: na parte que fica com o jogador, quando há canhoto)
- As cartelas entram no mesmo registro e numeração das simples, e valem no sorteio depois de vendidas
- **Reimprimir cartelas** usa o desenho simples, com os mesmos números: guarde o PDF do molde
- Veja os [requisitos do molde](#requisitos-de-moldes-personalizados)

### 4️⃣ Lista de Prêmios 🏆
- Adicione prêmios com tipo e descrição
- Remova prêmios individualmente ou limpe a lista
- A lista fica gravada em `premios.json` e é mantida ao recarregar a página
- Geração de PDF (até 6 cópias da lista por página A4)
- Até 14 prêmios por lista; se um texto não couber, o app avisa em vez de cortar
- Preview antes de imprimir

### 5️⃣ Sorteio
Feito para exibir num telão, com os números tirados de um globo físico.

**Na tela (público):**
- Último número sorteado em destaque, com a letra (ex.: **N 42**)
- Painel com os 75 números: os sorteados acesos na cor da coluna
- Contador (ex.: `13 de 75`)
- Faixa **🎉 BINGO!** com o Nº das cartelas ganhadoras, por tipo: Cartela cheia, Quina (linha), Coluna/diagonal e Quatro cantos

**Na barra lateral (operador):**
- Campo para digitar o número que saiu (aceita só 1-75 e recusa repetidos)
- Desfazer o último número
- **Conferir cartela**: mostra no telão a cartela do Nº informado, com os números marcados, o que falta para cada prêmio e um aviso se ela não foi vendida
- Reiniciar o sorteio, com confirmação (também reabre os prêmios encerrados)
- **Encerrar prêmio**: depois da entrega, o tipo sai do aviso de BINGO e dos próximos de bater; dá para reabrir
- **Próximos de bater**: cartelas vendidas a 1 ou 2 números de ganhar, com os números que faltam

> Os números sorteados ficam gravados em `sorteio.json`: recarregar a página (F5) mantém o sorteio.
>
> **Telão em outra janela:** abra o app em uma segunda janela, na aba Sorteio, e recolha a barra lateral. Ela acompanha a janela do operador a cada 2 segundos.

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
│       │   └── premio_card_generator.py
│       ├── assets/
│       │   ├── fonts/               # Fontes
│       │   └── moldes/              # Molde de exemplo (molde1.png)
│       ├── __init__.py
│       └── app.py                   # Aplicação Streamlit
├── tests/
│   ├── test_bingo_draw.py           # Testes do sorteio e da conferência
│   ├── test_molde_personalizado.py  # Testes do molde personalizado
│   ├── test_app.py                  # Testes do app com o Streamlit simulado
│   └── test_premio_manager.py       # Testes do gerenciador de prêmios
├── .streamlit/config.toml           # Aceita só conexões do próprio computador
├── .github/                         # Templates de PR e issue
├── cartelas.json                    # Registro de cartelas (gerado pelo app, ignorado pelo Git)
├── sorteio.json                     # Números sorteados (idem)
├── encerrados.json                  # Prêmios já entregues no sorteio (idem)
├── conferencia.json                 # Cartela em conferência no telão (idem)
├── premios.json                     # Lista de prêmios (idem)
├── .gitignore
├── pyproject.toml                   # Dependências
├── poetry.lock
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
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
Para qualquer modo:
- Formato PNG ou JPG
- Uma única grade de 5 colunas × 5 linhas (24 quadrados com FREE no centro, ou 25)
- Interior dos quadrados claro, porque os números são escritos em preto
- Grade em pé, com as colunas B‑I‑N‑G‑O da esquerda para a direita: a coluna mais à esquerda sempre recebe os números de 1 a 15
- A grade pode ficar em qualquer posição da imagem 

Para a **Detecção Automática**:
- Quadrados com borda escura bem definida
- Proporção entre largura e altura de 0,7 a 1,4
- Área de cada quadrado entre 3.000 e 20.000 px² por padrão (cerca de 55 a 140 px de lado), ajustável em "🔧 Ajustar Sensibilidade"
- Quadrados da mesma linha alinhados na horizontal (diferença de até ~30 px)
- No modo 24, o centro não pode ser detectado como quadrado (sem borda, ou com um logo por cima)
- Um cabeçalho B I N G O em caixas acima da grade é ignorado

Se a detecção falhar, use a **Grade Manual**: ajuste as bordas da grade até os números do exemplo caírem no centro dos quadrados. Ela supõe quadrados do mesmo tamanho e com espaços iguais.

O arquivo [`src/bingomagic/assets/moldes/molde1.png`](src/bingomagic/assets/moldes/molde1.png) é um molde de exemplo que funciona com a Detecção Automática no modo 24.

---

## 🧪 Testes
Os testes importam o pacote `bingomagic`, então rode-os depois da [instalação](#-instalação):
```bash
# Sorteio, conferência das cartelas e leitura dos Nº vendidos
poetry run python tests/test_bingo_draw.py

# Molde personalizado
poetry run python tests/test_molde_personalizado.py

# Gerenciador de prêmios
poetry run python tests/test_premio_manager.py

# App completo, com o Streamlit simulado
poetry run python tests/test_app.py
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
- [x] Exportação de cartelas em PDF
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

