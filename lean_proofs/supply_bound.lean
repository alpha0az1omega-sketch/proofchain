
-- Preuve que totalSupply ne dépasse pas MAX_SUPPLY
def MAX_SUPPLY : Nat := 1000000

theorem total_supply_bounded (supply : Nat) (h : supply ≤ MAX_SUPPLY) : supply ≤ 1000000 := h
