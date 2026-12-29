# Guia de Contribuição

Obrigado por considerar contribuir com o BingoMagic! 🎉

## Como Contribuir

### Reportando Bugs

Se você encontrou um bug, abra uma [issue](https://github.com/jeancarloscc/bingomagic/issues) usando o template **Reportar bug**, incluindo:

- **Descrição clara** do problema
- **Passos para reproduzir** o bug
- **Comportamento esperado** vs **comportamento atual**
- **Screenshots** (se aplicável)
- **Ambiente**: SO, versão do Python, versão das dependências

### Sugerindo Melhorias

Sugestões de novas funcionalidades são bem-vindas! Abra uma issue com:

- Descrição detalhada da funcionalidade
- Motivação e casos de uso
- Exemplos de como deveria funcionar

### Pull Requests

1. **Fork** o repositório
2. **Clone** seu fork:
   ```bash
   git clone https://github.com/seu-usuario/bingomagic.git
   cd bingomagic
   ```

3. **Instale o projeto** (o pacote `bingomagic` precisa estar instalado para o app e os testes):
   ```bash
   poetry install        # ou: pip install -e .
   ```

4. **Crie uma branch** para sua feature:
   ```bash
   git checkout -b feature/minha-nova-feature
   ```

5. **Faça suas mudanças** seguindo os padrões do projeto

6. **Teste** suas mudanças:
   ```bash
   poetry run python tests/test_bingo_draw.py
   poetry run python tests/test_molde_personalizado.py
   poetry run python tests/test_premio_manager.py
   poetry run python tests/test_app.py
   poetry run streamlit run src/bingomagic/app.py
   ```

7. **Commit** suas mudanças:
   ```bash
   git commit -m "feat: adiciona nova funcionalidade X"
   ```

8. **Push** para seu fork:
   ```bash
   git push origin feature/minha-nova-feature
   ```

9. Abra um **Pull Request** no repositório original, preenchendo o [template de PR](.github/PULL_REQUEST_TEMPLATE.md)

## Padrões de Código

### Python

- Siga a [PEP 8](https://pep8.org/)
- Use docstrings para funções e classes
- Nomes descritivos para variáveis e funções
- Máximo de 100 caracteres por linha

### Commits

Use mensagens de commit no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/), em português (os commits antigos do histórico ainda não seguem esse padrão):

- `feat:` - Nova funcionalidade
- `fix:` - Correção de bug
- `docs:` - Mudanças na documentação
- `style:` - Formatação, ponto e vírgula faltando, etc
- `refactor:` - Refatoração de código
- `test:` - Adição ou correção de testes
- `chore:` - Tarefas de manutenção

Exemplo:
```
feat: adiciona suporte para exportação em Excel
fix: corrige bug na detecção de moldes
docs: atualiza README com novas instruções
```

## Estrutura do Projeto

```
bingomagic/
├── src/bingomagic/
│   ├── core/          # Lógica de negócio (sem dependências externas)
│   ├── adapters/      # Interfaces com bibliotecas externas
│   └── assets/        # Recursos estáticos
└── tests/             # Testes unitários
```

### Princípios da Clean Architecture

- **Core** não deve depender de **Adapters**
- **Adapters** podem depender de **Core**
- Mantenha a lógica de negócio separada da interface

## Testes

Os testes ficam em `tests/` e usam funções `test_*` com `assert`. Cada arquivo também roda direto com `python` (o `pytest` não está nas dependências):

```bash
poetry run python tests/test_bingo_draw.py
poetry run python tests/test_molde_personalizado.py
poetry run python tests/test_premio_manager.py
poetry run python tests/test_app.py
```

- Adicione testes para novas funcionalidades
- Coloque a lógica testável em `core/` ou `adapters/`: importar `app.py` executa a interface do Streamlit (para testar as telas, use o `AppTest`, como em `tests/test_app.py`)
- Certifique-se de que todos os testes passam antes de fazer PR
- Use nomes descritivos para funções de teste

```python
def test_adicionar_premio_deve_incrementar_contador():
    manager = PremioManager()
    manager.adicionar_premio("Teste", "Quina")
    assert manager.total_premios() == 1
```

## Documentação

- Atualize o README.md se adicionar novas funcionalidades
- Adicione docstrings para novas funções e classes
- Use comentários para código complexo

## Dúvidas?

Se tiver dúvidas, abra uma issue ou entre em contato:
- Email: jeancc.costa@gmail.com

---

Obrigado por contribuir! 🙏
