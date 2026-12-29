# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Não lançado]

### ✨ Adicionado

- Reimpressão em PDF de cartelas já registradas, pelo Nº
- Conferência de cartela pelo Nº na aba Sorteio, com aviso se ela não foi vendida
- Encerramento de prêmios no sorteio: o tipo entregue sai do aviso de BINGO e dos próximos de bater
- Conferência de Quatro cantos
- Cartelas do Molde Personalizado entram no registro, com Nº impresso (em até dois lugares) e PDF de 4 por folha, e valem no sorteio
- `tests/test_app.py`: testes do app com o Streamlit simulado

### 🔧 Modificado

- Os números sorteados ficam gravados em `sorteio.json` e são mantidos ao recarregar a página
- A lista de prêmios fica gravada em `premios.json` e é mantida ao recarregar a página
- **Limpar registro** também apaga os números sorteados e os prêmios encerrados
- Os arquivos de dados são gravados por troca de arquivo, para não corromper se o computador desligar
- O app só aceita conexões do próprio computador (`.streamlit/config.toml`)
- O telão aberto em outra janela acompanha o sorteio e a conferência sozinho
- Os tipos de prêmio são os mesmos que o sorteio confere, mais "Personalizado"
- Molde Personalizado: a detecção é automática ao enviar a imagem, a Grade Manual tem bordas ajustáveis e um exemplo mostra o resultado antes de gerar
- **Incompatível:** `MoldePersonalizado` recebe a imagem aberta por `abrir` e usa uma lista de 25 centros no lugar do dicionário de células
- A geração mostra a prévia só da primeira cartela

### 🐛 Corrigido

- A lista de prêmios cortava descrições e títulos longos sem avisar
- Um intervalo enorme no Nº das cartelas (ex.: `1-5000000`) podia travar o app
- Fotos giradas usadas como molde ficavam com os números fora do lugar

### 🗑️ Removido

- Download de cada cartela simples em PNG (use Reimprimir cartelas)
- Clique Interativo, editor de JSON e downloads em PNG e JSON do Molde Personalizado
- `ConfiguradorInterativo`
- `BingoDraw.sortear_numero`, sem uso no app
- `docs/README.md` e `tests/gerar_exemplo_premios.py`

## [3.0.0] - 2026-12-22

### ✨ Adicionado

#### Cartelas e registro
- Cartela simples desenhada pelo app (título B I N G O, grade 5×5 e FREE), sem depender de imagem de molde
- Numeração das cartelas (`Nº 0001`…) que continua entre gerações
- Download de todas as cartelas em um único PDF, com 4 cartelas por folha A4 (300 DPI)
- Registro das cartelas geradas em `cartelas.json`, com botão para limpar o registro

#### Cartelas Vendidas
- Nova aba para cadastrar as cartelas pagas por número, lista ou intervalo (`1-20, 25, 30`)
- Só as cartelas vendidas são conferidas no sorteio

#### Sorteio
- Tela para telão: número atual em destaque, painel dos 75 números e contador
- Conferência automática a cada número: ganhadores de Cartela cheia, Quina e Coluna/diagonal exibidos no telão
- Lista de cartelas a 1 ou 2 números de ganhar, visível só para o operador
- Desfazer o último número e confirmação antes de reiniciar o sorteio

#### Testes e documentação
- `tests/test_bingo_draw.py`: sorteio, conferência das cartelas e leitura dos Nº vendidos
- `tests/test_molde_personalizado.py`: detecção automática de quadrados do molde
- Templates de Pull Request e de issue em `.github/`

### 🔧 Modificado

- **Incompatível:** o app passa a importar o pacote `bingomagic`; é preciso instalá-lo com `poetry install` ou `pip install -e .`
- **Incompatível:** os métodos de `MoldePersonalizado` e `ConfiguradorInterativo` recebem os bytes da imagem (`molde_bytes`) em vez do caminho do arquivo
- `ImageGenerator` desenha a cartela a partir da fonte e recebe o número da cartela
- `BingoDraw` guarda os números na ordem do sorteio
- A lista de prêmios comporta até 14 prêmios e avisa quando passa disso (antes, os que passavam de 10 eram descartados sem aviso)
- `molde1.png` passa a ser molde de exemplo para a aba Molde Personalizado
- Refatoração geral do código, removendo trechos desnecessários e código não utilizado
- A página da lista de prêmios é montada uma vez só para gerar o PDF e a prévia

### 🐛 Corrigido

- Números da aba Gerar Cartelas desenhados fora da grade
- Baixar uma cartela apagava as outras cartelas geradas da tela
- Upload de molde em PDF era aceito, mas quebrava o app (agora só PNG e JPG)
- Trocar de molde, tipo ou modo reaproveitava as coordenadas antigas
- Molde em tons de cinza causava erro ao gerar a cartela
- PDF da lista de prêmios cortava a 3ª linha de listas no fim da folha A4
- Detecção automática podia usar o cabeçalho BINGO como linha da grade ou colocar o FREE na posição errada
- Arquivos temporários de molde acumulavam no disco

### 🗑️ Removido

- Upload de molde em PDF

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
