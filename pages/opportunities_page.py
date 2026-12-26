from playwright.sync_api import Locator, Page, expect

from models.opportunity import OpportunityData
from pages.base_page import BasePage


class OpportunitiesPage(BasePage):
    """Page Object da lista e modal de Opportunities no Salesforce Lightning."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.heading = page.get_by_role("heading", name="Opportunities")
        self.new_button = page.get_by_role("button", name="New")

        # Escopo do Modal "New Opportunity"
        self.modal = page.get_by_role("dialog", name="New Opportunity")
        self.name_input = self.modal.get_by_label("Opportunity Name")
        self.amount_input = self.modal.get_by_label("Amount")
        self.stage_combobox = self.modal.get_by_role("combobox", name="Stage")
        self.save_button = self.modal.get_by_role("button", name="Save")

        # Seletores CSS atravessam o #shadow-root de <c-pipeline-summary> automaticamente!
        self.total_deals_kpi = page.locator("c-pipeline-summary .total-deals-kpi")
        self.closed_won_kpi = page.locator("c-pipeline-summary .closed-won-kpi")

    def expect_loaded(self) -> None:
        expect(self.heading).to_be_visible()

    def select_stage(self, stage_name: str) -> None:
        """
        Seleciona uma opção em um <lightning-combobox> customizado do Salesforce.

        TODO (Desafio 2):
        No Salesforce Lightning, picklists NÃO são <select> nativos (select_option falha!).
        Implemente os 2 cliques:
          1. Clique em `self.stage_combobox` para abrir a lista.
          2. Clique na option correspondente dentro de `self.modal`:
             `self.modal.get_by_role("option", name=stage_name, exact=True).click()`
        """
        raise NotImplementedError(
            "Complete o método select_stage() em pages/opportunities_page.py (Desafio 2)!"
        )

    def create_opportunity(self, data: OpportunityData) -> None:
        self.new_button.click()
        expect(self.modal).to_be_visible()

        self.name_input.fill(data.name)
        self.amount_input.fill(str(data.amount))

        if data.stage != "Prospecting":
            self.select_stage(data.stage)

        self.save_button.click()
        expect(self.modal).to_be_hidden()

    def row_by_name(self, opportunity_name: str) -> Locator:
        """Retorna a linha (<tr>) da tabela filtrada pelo nome da Opportunity."""
        return self.page.get_by_role("row").filter(has_text=opportunity_name)
