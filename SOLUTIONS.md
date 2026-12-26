# Gabarito Comentado dos 4 Desafios (Abra só depois de tentar!)

---

## Solução — Desafio 1 (`test_challenge_1_fix_flaky_selenium_habits`)

**Por que falhava:**
1. `#lwc-input-452` é gerado dinamicamente a cada reload (como no Salesforce LWC).
2. `assert opp_page.toast.is_visible()` avalia instantaneamente no milissegundo 0, antes do Toast assíncrono (~700ms) aparecer.

```python
@pytest.mark.challenge
def test_challenge_1_fix_flaky_selenium_habits(opp_page: OpportunitiesPage) -> None:
    opp_page.new_button.click()
    opp_page.name_input.fill("Cyberdyne AI")
    opp_page.save_button.click()

    expect(opp_page.toast).to_contain_text('Opportunity "Cyberdyne AI" was created.')
```

---

## Solução — Desafio 2 (`pages/opportunities_page.py` -> `select_stage`)

**Por que não usar `select_option`:** `<lightning-combobox>` é um botão `role="combobox"` que abre uma lista `role="listbox"` com itens `role="option"`.

```python
def select_stage(self, stage_name: str) -> None:
    self.stage_combobox.click()
    self.modal.get_by_role("option", name=stage_name, exact=True).click()
```

---

## Solução — Desafio 3 (`test_challenge_3_row_action_and_shadow_dom`)

**O pulo do gato:** `row_by_name` isola o `<tr>` certo com `.filter(has_text=...)`, e `opp_page.closed_won_kpi` atravessa o `#shadow-root` de `<c-pipeline-summary>` automaticamente!

```python
@pytest.mark.challenge
def test_challenge_3_row_action_and_shadow_dom(opp_page: OpportunitiesPage) -> None:
    acme_row = opp_page.row_by_name("Acme Cloud Migration")
    acme_row.get_by_role("button", name="Mark Won").click()

    opp_page.expect_toast_message('Opportunity "Acme Cloud Migration" moved to Closed Won.')
    expect(opp_page.closed_won_kpi).to_have_text("$75,000")
```

---

## Solução — Desafio 4 (`test_challenge_4_parametrize_multiple_stages`)

```python
@pytest.mark.challenge
@pytest.mark.parametrize(
    "deal_name,stage,amount",
    [
        ("Initech Licensing", "Qualification", 12000),
        ("Hooli Cloud Deal", "Proposal", 45000),
        ("Pied Piper Compression", "Closed Won", 95000),
    ],
)
def test_challenge_4_parametrize_multiple_stages(
    opp_page: OpportunitiesPage,
    deal_name: str,
    stage: str,
    amount: int,
) -> None:
    opp_page.create_opportunity(
        OpportunityData(name=deal_name, stage=stage, amount=amount)
    )
    row = opp_page.row_by_name(deal_name)
    expect(row).to_contain_text(stage)
```
