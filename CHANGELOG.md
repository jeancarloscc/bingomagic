# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2025-11-11

### ✨ Adicionado

#### Funcionalidade de Lista de Prêmios
- Gerenciador de prêmios com 8 tipos de premiação
- Geração de PDF profissional com layout tabular
- 6 listas por página A4 (300 DPI)
- Campos personalizáveis: título, data, hora, local, valor
- Preview antes de imprimir
- Suporte para até 10 prêmios por lista

#### Melhorias na Interface
- Nova aba "Lista de Prêmios"
- Formulários intuitivos para adicionar prêmios
- Visualização em tempo real dos prêmios cadastrados
- Botões de remoção individual e limpeza total

#### Testes e Documentação
- Testes unitários para gerenciador de prêmios
- Script de exemplo para geração de PDF
- Documentação completa no README.md
- Arquivo LICENSE (MIT)
- Guia de contribuição (CONTRIBUTING.md)

### 🔧 Modificado

- Atualizado pyproject.toml com descrição adequada
- Versão atualizada para 1.0.0
- README.md completamente reescrito com padrões profissionais
- Estrutura de documentação otimizada

### 🗑️ Removido

- Arquivos de documentação redundantes:
  - REFACTORING.md
  - RESUMO_IMPLEMENTACAO.md
  - ATUALIZACAO_LAYOUT.md
  - GUIA_RAPIDO_PREMIOS.md
  - LISTA_PREMIOS.md
- Moldes de exemplo desnecessários:
  - Bingos da mãe.png
  - WhatsApp Image 2025-11-08.jpeg
  - cartela_1.png

### 🏗️ Arquitetura

- Seguindo princípios de Clean Architecture
- Separação clara entre Core e Adapters
- Código modular e testável
- Fácil manutenção e extensibilidade

## [0.1.0] - 2025-11-08

### ✨ Adicionado

- Geração de cartelas de bingo padrão
- Sistema de moldes personalizados
- Três modos de detecção (Interativo, Automático, Manual)
- Sistema de sorteio interativo
- Interface Streamlit responsiva
- Suporte para 24 ou 25 quadrados
- Export em PNG e JSON

---

## Legenda

- ✨ `Adicionado` - Novas funcionalidades
- 🔧 `Modificado` - Mudanças em funcionalidades existentes
- 🗑️ `Removido` - Funcionalidades removidas
- 🐛 `Corrigido` - Correções de bugs
- 🔒 `Segurança` - Correções de vulnerabilidades
- 🏗️ `Arquitetura` - Mudanças na estrutura do projeto
