"""
DESAFIOS PRÁTICOS — AQUECIMENTO PARA SEGUNDA-FEIRA
Execute apenas um desafio por vez no terminal:
    pytest tests/test_challenges.py -k challenge_1
    pytest tests/test_challenges.py -k challenge_2
    pytest tests/test_challenges.py -k challenge_3
    pytest tests/test_challenges.py -k challenge_4
"""

from playwright.sync_api import expect
import pytest

from models.opportunity import OpportunityData
from pages.opportunities_page import OpportunitiesPage


# ==============================================================================
# DESAFIO 1: Corrigindo vícios de Selenium/Robot (IDs dinâmicos + Wait/Assert)
# ==============================================================================
@pytest.mark.challenge
def test_challenge_1_fix_flaky_selenium_habits(opp_page: OpportunitiesPage) -> None:
    """
    CONTEXTO: Um colega escreveu este teste pensando como no Selenium antigo:
      1. Tentou preencher o input pelo ID `#lwc-input-452` (mas o Salesforce muda o número a cada reload!).
      2. Usou `assert opp_page.toast.is_visible()` logo após clicar em Save — como o Salesforce
         tem latência assíncrona (~700ms), `is_visible()` checa no milissegundo 0 e retorna False!

    SUA MISSÃO:
      1. Substitua o locator quebrado `#lwc-input-452` pelo locator semântico do modal (`opp_page.name_input`
         ou `opp_page.modal.get_by_label("Opportunity Name")`).
      2. Substitua o `assert opp_page.toast.is_visible()` por uma Web-First Assertion (`expect(...)`)
         validando que o toast contém `'Opportunity "Cyberdyne AI" was created.'`.
    """
    opp_page.new_button.click()

    # BUG 1 abaixo: ID dinâmico estilo LWC que quebra em toda execução! (timeout curto para falhar rápido)
    opp_page.page.locator("#lwc-input-452").fill("Cyberdyne AI", timeout=1500)
    opp_page.save_button.click()

    # BUG 2 abaixo: is_visible() NÃO espera! Use expect(opp_page.toast).to_contain_text(...)
    assert opp_page.toast.is_visible()


# ==============================================================================
# DESAFIO 2: Picklist customizada do Salesforce (<lightning-combobox>) no POM
# ==============================================================================
@pytest.mark.challenge
def test_challenge_2_lightning_picklist_pom(opp_page: OpportunitiesPage) -> None:
    """
    CONTEXTO: No Salesforce Lightning, campos de seleção ( como Stage ) NÃO são `<select>`,
    são `<button role="combobox">` + `<div role="option">`.

    SUA MISSÃO:
      Abra o arquivo `pages/opportunities_page.py` e implemente o método `select_stage(self, stage_name: str)`.
      Quando terminar, este teste abaixo deve passar de primeira!
    """
    deal = OpportunityData(
        name="Umbrella BioTech",
        amount=80000,
        stage="Closed Won",
    )
    opp_page.create_opportunity(deal)

    opp_page.expect_toast_message('Opportunity "Umbrella BioTech" was created.')
    row = opp_page.row_by_name("Umbrella BioTech")
    expect(row).to_contain_text("Closed Won")


# ==============================================================================
# DESAFIO 3: Filtrando linhas na tabela + validando Shadow DOM (<c-pipeline-summary>)
# ==============================================================================
@pytest.mark.challenge
def test_challenge_3_row_action_and_shadow_dom(opp_page: OpportunitiesPage) -> None:
    """
    CONTEXTO: A tabela já inicia com 2 negócios:
      - 'Acme Cloud Migration' (Qualification, $25,000) -> possui botão 'Mark Won'
      - 'Globex ERP Expansion' (Closed Won, $50,000)
    Logo, o KPI 'Closed Won Revenue' dentro do Shadow DOM `<c-pipeline-summary>` inicia em '$50,000'.

    SUA MISSÃO:
      1. Localize a linha ('Acme Cloud Migration') usando `opp_page.row_by_name(...)`.
      2. Clique no botão `Mark Won` APENAS dessa linha (`row.get_by_role("button", name="Mark Won").click()`).
      3. Valide com `expect(...)` que:
         - O Toast exibiu `'Opportunity "Acme Cloud Migration" moved to Closed Won.'`
         - O KPI `opp_page.closed_won_kpi` (dentro do Shadow DOM!) atualizou de '$50,000' para '$75,000'.
    """
    # TODO: Escreva os 3 passos acima e remova o pytest.fail abaixo!
    pytest.fail("TODO Desafio 3: clique em 'Mark Won' na linha da Acme e valide o Shadow DOM KPI ($75,000)!")


# ==============================================================================
# DESAFIO 4: Data-Driven Test com @pytest.mark.parametrize
# ==============================================================================
@pytest.mark.challenge
def test_challenge_4_parametrize_multiple_stages(opp_page: OpportunitiesPage) -> None:
    """
    CONTEXTO: No Robot Framework você usava `Test Template`; no JUnit usava `@ParameterizedTest`.
    No Pytest, usamos `@pytest.mark.parametrize("deal_name,stage,amount", [...])`.

    SUA MISSÃO (requer Desafio 2 concluído!):
      1. Adicione o decorator `@pytest.mark.parametrize("deal_name,stage,amount", [...])` nesta função
         com pelo menos 3 cenários (ex: Qualification, Proposal e Closed Won).
      2. Receba `deal_name: str, stage: str, amount: int` nos parâmetros da função junto com `opp_page`.
      3. Crie a Opportunity usando `opp_page.create_opportunity(...)` e valide com `expect` que a linha
         criada na tabela contém o `stage` esperado!
    """
    pytest.fail("TODO Desafio 4: transforme este teste em parametrizado com @pytest.mark.parametrize!")
