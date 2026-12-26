# De Java, Selenium & Robot para Python, Pytest & Playwright (Foco: Salesforce UI)

Este guia foi desenhado sob medida para o seu perfil: **forte base em Orientação a Objetos (Java), SQL, APIs, Bash e Git**, com **1 ano de manutenção em Robot Framework** e noções de **POM no Selenium**, entrando agora em uma squad de **automação puramente UI em Salesforce com Python + Pytest + Playwright**.

---

## Parte 1 — O Básico Primeiro (Os 4 Pilares)

### 1.1 Python para quem vem do Java (OOP sem cerimônia)

A melhor notícia: como você domina OOP em Java, **você já sabe modelar Page Objects em Python**. A diferença é que o Python remove boilerplate (`public`, `;`, `{}` e getters/setters verbosos), mas mantém tipagem opcional (**Type Hints**) que deixa a IDE tão inteligente quanto no Java.

````carousel
```java
// JAVA + SELENIUM (Como você já conhece)
public class LoginPage {
    private final WebDriver driver;
    private final String url = "https://login.salesforce.com";

    public LoginPage(WebDriver driver) {
        this.driver = driver;
    }

    public void login(String user, String password) {
        driver.findElement(By.id("username")).sendKeys(user);
        driver.findElement(By.id("password")).sendKeys(password);
        driver.findElement(By.id("Login")).click();
    }
}
```
<!-- slide -->
```python
# PYTHON + PLAYWRIGHT (Equivalente moderno com Type Hints)
from playwright.sync_api import Page

class LoginPage:
    URL = "https://login.salesforce.com"

    def __init__(self, page: Page) -> None:
        self.page = page  # 'self' é o 'this' explícito do Java
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Log In")

    def login(self, user: str, password: str) -> None:
        self.username_input.fill(user)
        self.password_input.fill(password)
        self.login_button.click()
```
````

**Tradução rápida Java → Python que você vai ver todo dia no código:**
- `this` → `self` (no Python, ele é sempre o **primeiro parâmetro** de todo método de instância, mas você não passa ele na chamada: `login_page.login(u, p)`).
- Construtor `public MinhaClasse(...)` → `def __init__(self, ...):`.
- Convenção de nomes: Classes usam `PascalCase` (`OpportunityPage`), mas métodos, variáveis e arquivos usam `snake_case` (`create_opportunity`, `opportunity_page.py`).
- Encapsulamento: Não existe palavra-chave `private`. Usa-se `_atributo` (convenção de protegido/interno). Para getters elegantes, usa-se `@property`.
- DTOs / POJOs de massa de teste: Em vez de criar uma classe gigante com construtor e getters, usa-se `@dataclass`:

```python
from dataclasses import dataclass

@dataclass
class OpportunityData:
    name: str
    stage: str = "Prospecting"  # Valor default!
    amount: float = 15000.0
```

---

### 1.2 `.venv` e `.env` — Isolamento e Segredos do Projeto

No Java, o Maven/Gradle baixa JARs no `~/.m2` e monta o *classpath* do projeto. No Python, por padrão, pacotes instalados com `pip` iriam para o Python global do sistema (causando conflito de versões entre projetos).

- **`.venv` (Virtual Environment)**: É uma pasta dentro do projeto contendo um binário isolado do Python e suas bibliotecas (`pytest`, `playwright`, etc.).
- **`.env` (Environment Variables)**: Arquivo texto ignorado pelo Git (`.gitignore`) que guarda URLs de sandbox do Salesforce, usuários, senhas e tokens (`SF_BASE_URL=...`). A biblioteca `python-dotenv` carrega isso para `os.getenv("SF_BASE_URL")`.

> [!TIP]
> **Checklist Bash para verificar se `.venv` e `.env` estão intactos na máquina da empresa:**
> ```bash
> # 1. Descobrir qual é a branch principal real do repositório remoto
> git remote show origin | grep "HEAD branch"
>
> # 2. Checar se a pasta .venv existe e se o Python/pip internos funcionam sem erro
> ls -la .venv
> source .venv/bin/activate
> which python && python --version
> python -m pip check          # Verifica se há dependências quebradas!
> pytest --version             # Confirma se o pytest está instalado na venv
>
> # 3. Checar se os binários dos browsers do Playwright estão baixados
> playwright --version
> # (Se faltar browser quando rodar um teste: playwright install chromium)
>
> # 4. Verificar o .env sem expor senhas na tela compartilhada!
> test -f .env && echo ".env existe!" || echo "FALTA criar .env a partir do .env.example"
> cut -d= -f1 .env | grep -v '^#'   # Lista APENAS os nomes das chaves, sem mostrar as senhas!
> ```

---

### 1.3 Pytest do Zero (O motor de execução)

Esqueça classes herdando de `BaseTest` com `@BeforeMethod` / `@AfterMethod` (JUnit/TestNG) ou blocos `Suite Setup` / `Test Teardown` (Robot Framework). O **Pytest** funciona por **convenção + injeção de dependência (Fixtures)**:

1. **Descoberta automática**: Todo arquivo `test_*.py` (ou `*_test.py`) e toda função `def test_*():` vira um teste automaticamente.
2. **`assert` puro do Python**: Nada de `Assert.assertEquals(a, b)`. Para dados puros usa-se `assert valor == esperado` (o Pytest reescreve o bytecode e mostra um *diff* rico quando falha). Para elementos de tela no Playwright, usa-se `expect(...)`.
3. **Fixtures e `conftest.py` (O coração do Pytest)**:
   - Uma `@pytest.fixture` prepara algo que o teste precisa (login, página aberta, massa de dados) e limpa depois do `yield`.
   - Qualquer função `def test_algo(minha_fixture):` que declarar o **nome da fixture como parâmetro** recebe o retorno dela injetado automaticamente!
   - O arquivo `conftest.py` disponibiliza fixtures para toda a pasta (e subpastas) **sem precisar de `import`**.

```mermaid
flowchart LR
    ENV[".env (Credenciais Sandbox)"] --> CONF["conftest.py (@pytest.fixture)"]
    CONF -->|"Antes do yield: Setup"| PAGE["Page autenticada / POM"]
    PAGE -->|"Injeção por nome do parâmetro"| TEST["test_create_opportunity(opp_page)"]
    TEST -->|"Depois do yield: Teardown"| CLEAN["Fecha Context / Salva Trace"]
```

```python
# Exemplo de fixture com Setup + Teardown no conftest.py
import pytest
from pages.opportunity_page import OpportunityPage

@pytest.fixture
def opp_page(page) -> OpportunityPage:
    # 'page' já vem pronto do plugin oficial pytest-playwright!
    # --- SETUP ---
    opportunity_po = OpportunityPage(page)
    opportunity_po.navigate()
    yield opportunity_po
    # --- TEARDOWN (executa mesmo se o teste falhar!) ---
    print("Finalizando teste de Opportunity...")
```

---

### 1.4 Playwright — Como ele controla o navegador

O Playwright trabalha com uma hierarquia de **3 camadas** que explica por que ele é absurdamente rápido:

```mermaid
flowchart TD
    B["1. Browser (Processo do Chromium / Firefox / WebKit)<br/>Pesado: sobe 1x por sessão de testes"]
    C1["2. BrowserContext (Teste A)<br/>Perfil anônimo isolado (cookies/cache próprios) — cria em milissegundos!"]
    C2["2. BrowserContext (Teste B)<br/>Outro perfil 100% isolado no mesmo Browser"]
    P1["3. Page (Aba 1 do Teste A)"]
    P2["3. Page (Pop-up / Aba 2 do Teste A)"]
    P3["3. Page (Aba 1 do Teste B)"]

    B --> C1
    B --> C2
    C1 --> P1
    C1 --> P2
    C2 --> P3
```

- **`Locator` é *lazy* (preguiçoso)**: No Selenium, `driver.findElement(...)` busca o elemento naquele exato milissegundo e lança `NoSuchElementException` se a tela ainda estiver carregando (ou `StaleElementReferenceException` se o React/Salesforce re-renderizar o DOM depois). No Playwright, `btn = page.get_by_role("button", name="Save")` é apenas a **receita de busca** — ele só resolve o elemento na hora da ação (`.click()`) e re-consulta o DOM automaticamente se a tela re-renderizar!

---

## Parte 2 — Principais Diferenças (De onde você vem → Para onde você vai)

### 2.1 Arquitetura: Selenium/Robot vs Playwright

```mermaid
sequenceDiagram
    participant T as Seu Teste (Python)
    participant D as ChromeDriver (no Selenium)
    participant B as Navegador (Chromium)

    Note over T,B: SELENIUM / ROBOT (SeleniumLibrary): HTTP Request por comando
    T->>D: HTTP POST /element (acha botão)
    D->>B: Comando interno
    B-->>D: Element ID
    D-->>T: HTTP 200 OK
    T->>D: HTTP POST /click (clica)

    Note over T,B: PLAYWRIGHT: Conexão WebSocket persistente (CDP)
    T->>B: WebSocket: click("role=button[name='Save']")
    Note right of B: Playwright aguarda automaticamente:<br/>1. Existir no DOM<br/>2. Estar visível<br/>3. Parar animação<br/>4. Estar habilitado<br/>5. Não estar coberto por modal/spinner
    B-->>T: Evento concluído!
```

### 2.2 Tabela de Bolso: Equivalências Diretas

| Conceito | Robot Framework (`SeleniumLibrary`) | Java + Selenium + JUnit | Python + Pytest + Playwright |
| :--- | :--- | :--- | :--- |
| **Setup / Teardown** | `Test Setup` / `Test Teardown` | `@BeforeEach` / `@AfterEach` | `@pytest.fixture` com `yield` no `conftest.py` |
| **Reuso de Keywords/Ações** | `*** Keywords ***` em `.robot` | Métodos em Classes POM | Métodos em Classes POM (`pages/*.py`) |
| **Esperar elemento** | `Wait Until Element Is Visible` | `new WebDriverWait(d, 10).until(...)` | **Automático** nas ações e no `expect()`! |
| **Digitar texto** | `Input Text  id:user  admin` | `el.clear(); el.sendKeys("admin");` | `locator.fill("admin")` (limpa e preenche) |
| **Asserção na UI** | `Element Should Contain  ...` | `assertEquals("OK", el.getText())` | `expect(locator).to_contain_text("OK")` (faz retry!) |
| **Tags / Filtros** | `[Tags]  smoke` → `robot -i smoke` | `@Tag("smoke")` | `@pytest.mark.smoke` → `pytest -m smoke` |
| **Data-Driven** | `Test Template` | `@ParameterizedTest` | `@pytest.mark.parametrize("stage", [...])` |
| **Shadow DOM (Salesforce!)** | Sofre / exige `dom:` ou JS | `el.getShadowRoot().findElement(...)` | **Automático!** Seletores CSS/Role atravessam Shadow DOM! |

> [!WARNING]
> **O Erro nº 1 de quem vem do Selenium/Robot para o Playwright:**
> Nunca faça `assert page.locator(".toast").is_visible()`!
> - `locator.is_visible()` checa **instantaneamente** (sem esperar!) e retorna `True/False` — seu teste vai quebrar (*flaky*) se o Salesforce demorar 400ms para mostrar o Toast.
> - **Sempre use Web-First Assertions**: `expect(page.locator(".toast")).to_be_visible()` — o Playwright fica tentando de forma inteligente até o timeout padrão (ex: 5s ou 10s).

---

## Parte 3 — O que importa AGORA (Segunda-feira) vs DEPOIS

### 3.1 AGORA (Semana 1: Entender o Repo, Manutenção e Sobrevivência em Salesforce)

Quando você receber acesso ao repositório da squad na segunda-feira, procure estes **5 arquivos/pastas** nessa ordem:

1. **`pyproject.toml` ou `pytest.ini` + `requirements.txt`**: Mostra argumentos padrão do Pytest (`addopts`, `base_url`, markers registrados como `smoke`, `regression`) e bibliotecas usadas.
2. **`.env.example` (ou `config.py` / `settings.py`)**: Mostra todas as variáveis que você precisa pedir ao líder técnico/QA da squad (URL da Sandbox Salesforce, user de automação, etc.).
3. **`conftest.py` (na raiz ou em `tests/conftest.py`)**: **Leia este arquivo primeiro antes de qualquer teste!** É ali que você vai descobrir:
   - Como o login no Salesforce é feito (se faz login na tela ou carrega um arquivo `auth.json` via `storage_state`).
   - Quais fixtures já existem prontas para você usar nos testes.
4. **`pages/` (ou `src/pages/`)**: Veja o padrão de POM adotado pela squad (se herdam de uma `BasePage`, como nomeiam locators e métodos).
5. **Particularidades de UI do Salesforce Lightning (LWC) que você vai encontrar:**
   - **Shadow DOM em tudo**: O Salesforce Lightning usa *Lightning Web Components* (`<lightning-input>`, `<lightning-combobox>`, `<records-lwc-detail-panel>`). O Playwright **atravessa Shadow DOM nativamente** com `get_by_role`, `get_by_label`, `get_by_text` e `locator("css")`. *(Atenção: apenas **XPath** `//div[...]` **NÃO** atravessa Shadow DOM! Evite XPath no Salesforce!)*
   - **IDs Dinâmicos**: Um `<input id="input-482">` vira `id="input-519"` na próxima execução. Nunca use IDs numéricos gerados pelo LWC; prefira `page.get_by_role("textbox", name="Opportunity Name")` ou `page.get_by_label("Opportunity Name")`.
   - **Picklists do Lightning (`<lightning-combobox>`)**: Não são `<select>` nativos do HTML! `select_option()` não funciona neles. O padrão no Salesforce é: **2 cliques** → clica no `combobox` para abrir a lista e clica na `option`:
     ```python
     page.get_by_role("combobox", name="Stage").click()
     page.get_by_role("option", name="Qualification", exact=True).click()
     ```
   - **Telas do Classic / Visualforce / Relatórios dentro do Lightning**: Muitas vezes rodam dentro de um `<iframe>`. No Playwright, não existe `driver.switchTo().frame()` (que te prende lá dentro); você usa `frame = page.frame_locator("iframe[title='...']")` e encadeia `frame.get_by_role(...)`!
   - **Debug Cirúrgico para Manutenção**:
     - Ver o navegador rodando devagar: `pytest tests/test_opp.py --headed --slowmo 500`
     - Pausar o teste no meio e abrir o **Playwright Inspector**: coloque `page.pause()` na linha que está falhando!
     - Gravar/inspecionar seletores clicando na tela: `playwright codegen https://sua-sandbox.sandbox.my.salesforce.com`

### 3.2 DEPOIS (Mês 2+: Criando do Zero e Subindo a Barra na Squad)

Quando você já estiver confortável editando testes, estes são os tópicos que diferenciam quem só dá manutenção de quem arquiteta automação:
1. **`storage_state` (Autenticação reutilizável)**: Logar 1 única vez no início da suíte, salvar cookies/localStorage em `.auth/user.json` (`context.storage_state(path=...)`) e abrir todos os testes já logados — economiza 15 segundos por teste e evita bloqueio de MFA/rate-limit do Salesforce!
2. **Component Object Model (além do POM)**: No Salesforce, o cabeçalho, o *App Launcher* (ícone dos 9 pontinhos), os Modais de criação e os *Toasts* verdes de confirmação são iguais em *Account*, *Lead*, *Case* e *Opportunity*. Extrair classes de componente (`LightningToast`, `LightningLookup`, `AppLauncher`) evita duplicar código em 30 Page Objects.
3. **Trace Viewer no CI/CD (`--tracing retain-on-failure`)**: Gera um `trace.zip` quando um teste quebra na pipeline. Com `playwright show-trace trace.zip`, você vê **a timeline quadro a quadro, o DOM clicável de antes/depois de cada clique, o console e os requests de rede**.
4. **Escopo de Seletores (Chaining / Filtering)**: Quando há várias linhas numa tabela do Salesforce:
   ```python
   row = page.get_by_role("row").filter(has_text="Acme Deal")
   row.get_by_role("button", name="Edit").click()
   ```
5. **Paralelismo com `pytest-xdist` (`pytest -n auto`)**: Como cada teste usa um `BrowserContext` isolado, você roda 4 ou 8 fluxos de Salesforce em paralelo desde que as massas de dados não colidam.

---

## Parte 4 — Desafios Práticos (Laboratório Local "Mini-Salesforce Lightning")

Montei neste ambiente o projeto [`salesforce-qa-lab`](file:///home/antigravity/salesforce-qa-lab) simulando a arquitetura exata de uma squad real (**Python + `.venv` + `.env` + Pytest + Playwright + POM**) sobre um **Mock de Salesforce Lightning** (com *Login*, *App Launcher*, *Shadow DOM Web Component*, *Lightning Combobox Picklist*, *Tabela de Opportunities* e *Toast assíncrono*).

### Estrutura do Laboratório
- [`.env`](file:///home/antigravity/salesforce-qa-lab/.env) & [`pyproject.toml`](file:///home/antigravity/salesforce-qa-lab/pyproject.toml): Configurações de ambiente e Pytest.
- [`mock_salesforce/index.html`](file:///home/antigravity/salesforce-qa-lab/mock_salesforce/index.html): Aplicação local estilo Salesforce Lightning (com LWC Shadow DOM real, IDs dinâmicos, modal, picklist customizada e atraso assíncrono realista).
- [`conftest.py`](file:///home/antigravity/salesforce-qa-lab/conftest.py): Fixtures carregando `.env`, subindo o servidor local automaticamente e injetando Page Objects.
- [`pages/`](file:///home/antigravity/salesforce-qa-lab/pages): Page Objects escritos com Type Hints (`LoginPage`, `OpportunitiesPage`).
- [`tests/test_example_reference.py`](file:///home/antigravity/salesforce-qa-lab/tests/test_example_reference.py): Teste completo **100% funcional** para você usar como gabarito de consulta.
- [`tests/test_challenges.py`](file:///home/antigravity/salesforce-qa-lab/tests/test_challenges.py): **4 Desafios Práticos Progressivos** para resolvermos juntos (ou você rodar na sua máquina):
  1. **Desafio 1 (Básico — Locators & Web-First Assertions)**: Corrigir um teste *flaky* estilo Selenium (que usa ID dinâmico quebrado + `is_visible()` sem espera) para seletores semânticos do Playwright + `expect()`.
  2. **Desafio 2 (Salesforce Picklist + POM)**: Implementar no Page Object o método para selecionar um `Stage` em um `<lightning-combobox>` customizado e criar uma *Opportunity*.
  3. **Desafio 3 (Shadow DOM no LWC)**: Extrair e validar o resumo dentro de um Web Component com `#shadow-root (open)` (onde XPath falha, mas Playwright brilha) e filtrar uma linha específica na tabela.
  4. **Desafio 4 (Pytest Fixtures & `@pytest.mark.parametrize`)**: Transformar testes repetidos em um teste parametrizado criando múltiplas *Opportunities* (`Qualification`, `Closed Won`) usando `@dataclass` ou tuplas.
