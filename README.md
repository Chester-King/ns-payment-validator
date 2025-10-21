# Crypto Payment Validator

**Multi-chain USDC payment validator for Ethereum, Base, and Solana**

Validates transaction hashes as proof-of-payment across multiple blockchain networks with comprehensive edge case handling.

---

## TL;DR

Production-ready Python validator that verifies USDC transactions across 3 chains:
- **Ethereum Mainnet**
- **Base (L2)**
- **Solana Mainnet**

**Results**: 100% accuracy • 24 test transactions • All edge cases handled

---

## Quick Start

### Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Edit `payment_validator.py` (line 23):

```python
ALCHEMY_API_KEY = "your-alchemy-api-key-here"  # Get free key from alchemy.com
CSV_FILE = "test_transactions.csv"
TOLERANCE = 1.0  # ±1 USDC tolerance
OUTPUT_CSV = "validation_results.csv"
```

### Run

```bash
python payment_validator.py
```

---

## Features

### Multi-Chain Support
- ✅ Ethereum Mainnet
- ✅ Base (Layer 2)
- ✅ Solana Mainnet

### Validation
- ✅ Recipient address verification
- ✅ Currency verification (USDC only)
- ✅ Amount validation (configurable ±1 USDC tolerance)
- ✅ Transaction status checking

### Edge Cases Handled
- ✅ Direct wallet-to-wallet transfers
- ✅ DEX swaps (Uniswap, SushiSwap, etc.)
- ✅ Aggregator transactions (1inch, Jupiter, etc.)
- ✅ Multi-hop routing
- ✅ Cross-program invocations (Solana)

---

## Usage

### Command Line (CSV Batch)

```bash
python payment_validator.py
```

Input CSV format:
```csv
chain,tx_hash,recipient_address,expected_amount
ethereum,0x4f2bca...,0xCdDc0...,3000
base,0x56187c...,0xCdDc0...,1500
solana,2yZRoT2a...,7dHtnRY...,2000
```

Output: Terminal display + `validation_results.csv`

### Python API

```python
from crypto_validator import CryptoPaymentValidator

validator = CryptoPaymentValidator(
    alchemy_api_key='your-key',
    tolerance=1.0  # ±1 USDC tolerance
)

result = validator.validate_payment(
    chain='ethereum',
    tx_hash='0x4f2bca3d...',
    recipient_address='0xCdDc0E...',
    expected_amount=3000.0,
    currency='USDC'
)

if result['valid']:
    print(f"✓ Received: {result['received_amount']} USDC")
else:
    print(f"✗ Error: {result['error']}")
```

---

## How It Works

### Ethereum & Base (EVM)

1. Fetches transaction receipt from Alchemy
2. Parses all event logs for ERC-20 Transfer events
3. Identifies USDC by contract address
4. Extracts recipient and amount
5. Validates against expected values

**Why this works for complex transactions:**
Even in DEX swaps and aggregators, the final USDC Transfer event is always emitted.

### Solana

1. Fetches transaction with parsed instructions
2. **Method A**: Parse SPL Token transfer instructions
3. **Method B**: Analyze token balance changes (pre vs post)
4. Identifies USDC by mint address
5. Validates against expected values

**Why two methods:**
- Direct transfers appear in instructions
- Complex routes may not show recipient in instructions
- Balance changes always reflect final result
- Dual-method ensures no transaction is missed

---

## Test Results

**24 real transactions tested:**

| Metric | Result |
|--------|--------|
| Valid Detected | 18/18 (100%) |
| Invalid Rejected | 6/6 (100%) |
| Accuracy | 24/24 (100%) |
| Response Time | 1-2s (EVM), 0.5-1s (Solana) |

**Test Coverage:**
- ✅ Direct transfers
- ✅ DEX swaps
- ✅ Aggregator routing
- ✅ Tolerance edge cases
- ✅ All failure modes

---

## Files

| File | Purpose |
|------|---------|
| `payment_validator.py` | CLI entry point for CSV batch processing |
| `crypto_validator.py` | Unified API for all chains |
| `ethfetch.py` | Ethereum validator |
| `basefetch.py` | Base validator |
| `solanafetch.py` | Solana validator |
| `requirements.txt` | Python dependencies |
| `test_transactions.csv` | 24 test transactions |

---

## Architecture

```
payment_validator.py (CLI)
         ↓
crypto_validator.py (Unified API)
         ↓
    ┌────┴────┬─────────┐
    ↓         ↓         ↓
ethfetch  basefetch  solanafetch
    ↓         ↓         ↓
      Alchemy API RPC
```

---

## Configuration

### Tolerance

Configurable tolerance for amount validation (default ±1 USDC):

```python
# payment_validator.py
TOLERANCE = 1.0  # Change to 2.0 for ±2 USDC, etc.
```

**Why tolerance?**
- DEX slippage
- Fee deductions
- Rounding differences

### USDC Contract Addresses

- **Ethereum**: `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`
- **Base**: `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`
- **Solana**: `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`

---

## API Integration Examples

### Flask

```python
from flask import Flask, request, jsonify
from crypto_validator import CryptoPaymentValidator

app = Flask(__name__)
validator = CryptoPaymentValidator(alchemy_api_key='your-key')

@app.route('/validate', methods=['POST'])
def validate():
    data = request.json
    result = validator.validate_payment(**data)
    return jsonify(result)
```

### Django

```python
from django.http import JsonResponse
from crypto_validator import CryptoPaymentValidator

validator = CryptoPaymentValidator(alchemy_api_key='your-key')

def validate_payment(request):
    data = json.loads(request.body)
    result = validator.validate_payment(**data)
    return JsonResponse(result)
```

---

## Troubleshooting

### "Transaction not found"
- Wait for confirmation (ETH: ~15s, Solana: ~1s)
- Verify mainnet RPC URLs
- Check transaction exists on block explorer

### "No USDC transfer found"
- Verify recipient address is correct
- Confirm transaction succeeded on block explorer
- Ensure token is USDC (not USDT, DAI, etc.)

### "Amount outside tolerance"
- Check expected amount in CSV
- Verify actual amount on block explorer
- Adjust tolerance if needed

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.8+ |
| Blockchain Library | Web3.py |
| RPC Provider | Alchemy API |
| Chains | Ethereum, Base, Solana |
| Token | USDC |

---

## Documentation

- **README.md** (this file) - Quick start & API usage
- **IMPLEMENTATION.md** - Detailed technical documentation
- **TOLERANCE_TEST_RESULTS.md** - Test results with different tolerance values

---

## Security Notes

⚠️ **Important**:
- Never commit API keys to git
- Get free Alchemy API key: https://www.alchemy.com/
- Replace `your-alchemy-api-key-here` in `payment_validator.py`

---

**Built for Network School** | Python 3 | January 2025
