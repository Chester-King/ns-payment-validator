# Tolerance Testing Results

## Test Dataset
- **Total Transactions**: 34
  - Solana: 7 transactions
  - Ethereum: 16 transactions
  - Base: 11 transactions
- **Source**: Real on-chain USDC transactions

---

## Test 1: Default Tolerance (±1.0 USDC)

**Configuration:**
```python
TOLERANCE = 1.0
```

**Results:**
- ✅ Valid: 34/34 (100%)
- ❌ Invalid: 0/34 (0%)

**Key Finding:**
All transactions passed, including one with a small difference of +0.048 USDC, which is well within the ±1 USDC tolerance.

**Output File:** `validation_results.csv`

---

## Test 2: Strict Tolerance (±0.01 USDC)

**Configuration:**
```python
TOLERANCE = 0.01
```

**Results:**
- ✅ Valid: 33/34 (97.1%)
- ❌ Invalid: 1/34 (2.9%)

**Failed Transaction:**
- Chain: Base
- TX: `0x197b59edba002f97c64ea9a0f368681254a6f88f7922086532f5e9a75df3c941`
- Expected: 1500.00 USDC
- Received: 1500.048386 USDC
- Difference: +0.048 USDC (exceeds ±0.01 tolerance)

**Key Finding:**
With strict tolerance, transactions with even tiny variations (like DEX slippage of 0.048 USDC) are rejected.

**Output File:** `validation_results_strict.csv`

---

## Comparison

| Tolerance | Valid | Invalid | Success Rate | Use Case |
|-----------|-------|---------|--------------|----------|
| ±0.01 USDC | 33/34 | 1/34 | 97.1% | Exact matching, direct transfers only |
| ±1.0 USDC | 34/34 | 0/34 | 100% | Real-world usage (DEX, aggregators, etc.) |

---

## How to Change Tolerance

Simply edit `payment_validator.py` line 25:

```python
# For strict matching (±10 cents)
TOLERANCE = 0.10

# For default matching (±1 USDC)
TOLERANCE = 1.0

# For lenient matching (±5 USDC)
TOLERANCE = 5.0

# For very lenient matching (±10 USDC)
TOLERANCE = 10.0
```

---

## CSV Output Format

Both output files contain:

```csv
chain,tx_hash,recipient_address,expected_amount,valid,received_amount,amount_difference,error
solana,2yZRoT2a...,7dHtnRY...,2000.0,PASS,2000.0,0.0,
base,0x197b59...,0xCdDc0E...,1500.0,FAIL,1500.048386,0.04838,
```

**Columns:**
- `chain`: Blockchain (ethereum, base, solana)
- `tx_hash`: Transaction hash/signature
- `recipient_address`: Recipient wallet
- `expected_amount`: Expected USDC amount
- `valid`: **PASS** or **FAIL**
- `received_amount`: Actual USDC received
- `amount_difference`: Difference from expected
- `error`: Error message (if failed)

---

## Conclusion

✅ **Tolerance feature is working perfectly**
- Easy to configure (single line change)
- Affects all chains consistently
- Results clearly show PASS/FAIL in CSV
- Different tolerances produce expected different results
