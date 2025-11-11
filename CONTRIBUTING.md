# Guia de Contribuição

Obrigado por considerar contribuir com o BingoMagic! 🎉

## Como Contribuir

### Reportando Bugs

Se você encontrou um bug, abra uma [issue](https://github.com/jeancarloscc/bingomagic/issues) incluindo:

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

3. **Crie uma branch** para sua feature:
   ```bash
   git checkout -b feature/minha-nova-feature
   ```

4. **Faça suas mudanças** seguindo os padrões do projeto

5. **Teste** suas mudanças:
   ```bash
   python tests/test_premio_manager.py
   streamlit run src/bingomagic/app.py
   ```

6. **Commit** suas mudanças:
   ```bash
   git commit -m "feat: adiciona nova funcionalidade X"
   ```

7. **Push** para seu fork:
   ```bash
   git push origin feature/minha-nova-feature
   ```

8. Abra um **Pull Request** no repositório original

## Padrões de Código

### Python

- Siga a [PEP 8](https://pep8.org/)
- Use docstrings para funções e classes
- Nomes descritivos para variáveis e funções
- Máximo de 100 caracteres por linha

### Commits

Use mensagens de commit seguindo o padrão:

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

- Adicione testes para novas funcionalidades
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
