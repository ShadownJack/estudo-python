"""
ARQUIVO DE REFERÊNCIA (100% FUNCIONAL)
Use este arquivo como consulta para ver o padrão completo de:
- Injeção de Fixtures do Pytest (sem herança de BaseTest!)
- Page Object Model (POM) com Type Hints
- Web-First Assertions com `expect(...)` aguardando Toast assíncrono e Shadow DOM
"""

from playwright.sync_api import expect
import pytest

from models.opportunity import OpportunityData
from pages.login_page import LoginPage
from pages.opportunities_page import OpportunitiesPage


@pytest.mark.smoke
def test_invalid_login_shows_alert(login_page: LoginPage) -> None:
    login_page.login("errado@empresa.sandbox", "SenhaInvalida")
    login_page.expect_invalid_login_error()


@pytest.mark.smoke
def test_create_prospecting_opportunity_updates_table_and_shadow_kpi(
    opp_page: OpportunitiesPage,
) -> None:
    # Estado inicial vindo do Shadow DOM (<c-pipeline-summary>)
    expect(opp_page.total_deals_kpi).to_have_text("2")

    new_deal = OpportunityData(name="Wayne Enterprises Security", amount=35000)
    opp_page.create_opportunity(new_deal)

    # Aguarda automaticamente o Toast assíncrono (que demora ~700ms após o clique em Save)
    opp_page.expect_toast_message('Opportunity "Wayne Enterprises Security" was created.')

    # Verifica linha na tabela e atualização do KPI dentro do Shadow DOM
    row = opp_page.row_by_name("Wayne Enterprises Security")
    expect(row).to_contain_text("Prospecting")
    expect(row).to_contain_text("$35,000")
    expect(opp_page.total_deals_kpi).to_have_text("3")
