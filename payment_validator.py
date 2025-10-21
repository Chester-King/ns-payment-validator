#!/usr/bin/env python3
"""
Network School Crypto Payment Validator
========================================

Validates USDC payment transactions across Ethereum, Base, and Solana chains.

This script reads transactions from transactions.csv and validates each one,
checking that:
- The recipient address matches
- The currency is USDC
- The received amount is within ±1 USDC of the expected amount

Usage:
    python payment_validator.py
"""

import csv
from typing import List, Dict
from crypto_validator import CryptoPaymentValidator

# Alchemy API Configuration
ALCHEMY_API_KEY = "your-alchemy-api-key-here"  # Get your free API key from https://www.alchemy.com/
CSV_FILE = "test_transactions.csv"
TOLERANCE = 1.0  # Acceptable difference in USDC (change this to any dollar amount)
OUTPUT_CSV = "validation_results.csv"  # Results will be saved here


def load_transactions(csv_file: str) -> List[Dict]:
    """Load transactions from CSV file"""
    with open(csv_file, 'r') as file:
        reader = csv.DictReader(file)
        return list(reader)


def print_header(tolerance: float):
    """Print validation header"""
    print("\n" + "="*80)
    print("NETWORK SCHOOL - CRYPTO PAYMENT VALIDATOR".center(80))
    print("="*80)
    print("\nSupported Chains: Ethereum, Base, Solana")
    print("Supported Currency: USDC")
    print(f"Tolerance: ±{tolerance} USDC")
    print("="*80)


def print_transaction_header(idx: int, total: int, tx: Dict):
    """Print transaction details"""
    print(f"\n{'─'*80}")
    print(f"Transaction [{idx}/{total}]")
    print(f"{'─'*80}")
    print(f"Chain:            {tx['chain'].upper()}")
    print(f"TX Hash:          {tx['tx_hash']}")
    print(f"Recipient:        {tx['recipient_address']}")
    print(f"Expected Amount:  {float(tx['expected_amount']):.2f} USDC")


def print_result(result: Dict):
    """Print validation result"""
    if result['valid']:
        print(f"\n{'✓ VALID'.center(80)}")
        print(f"Received Amount:  {result['received_amount']:.2f} USDC")
        print(f"Difference:       {result['amount_difference']:+.2f} USDC")
    else:
        print(f"\n{'✗ INVALID'.center(80)}")
        print(f"Error: {result.get('error', 'Unknown error')}")


def print_summary(results: List[Dict]):
    """Print validation summary"""
    print("\n" + "="*80)
    print("VALIDATION SUMMARY".center(80))
    print("="*80)

    total = len(results)
    valid = sum(1 for r in results if r['valid'])
    invalid = total - valid
    success_rate = (valid / total * 100) if total > 0 else 0

    print(f"\nTotal Transactions:  {total}")
    print(f"✓ Valid:             {valid}")
    print(f"✗ Invalid:           {invalid}")
    print(f"Success Rate:        {success_rate:.1f}%")

    # Breakdown by chain
    chains = set(r['chain_input'] for r in results)
    print(f"\nBreakdown by Chain:")
    print(f"{'─'*80}")

    for chain in sorted(chains):
        chain_results = [r for r in results if r['chain_input'] == chain]
        chain_valid = sum(1 for r in chain_results if r['valid'])
        chain_total = len(chain_results)
        chain_rate = (chain_valid / chain_total * 100) if chain_total > 0 else 0

        status = "✓" if chain_valid == chain_total else "✗"
        print(f"{status} {chain.upper():12} {chain_valid}/{chain_total} valid ({chain_rate:.0f}%)")

    print("="*80 + "\n")


def save_results_to_csv(results: List[Dict], output_file: str):
    """Save validation results to CSV"""
    if not results:
        return

    # Define CSV columns
    fieldnames = [
        'chain', 'tx_hash', 'recipient_address', 'expected_amount',
        'valid', 'received_amount', 'amount_difference', 'error'
    ]

    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for result in results:
            row = {
                'chain': result.get('chain_input', ''),
                'tx_hash': result.get('tx_hash_input', result.get('tx_hash', result.get('tx_signature', ''))),
                'recipient_address': result.get('recipient_input', result.get('recipient', '')),
                'expected_amount': result.get('expected_amount_input', result.get('expected_amount', '')),
                'valid': 'PASS' if result.get('valid') else 'FAIL',
                'received_amount': result.get('received_amount', ''),
                'amount_difference': result.get('amount_difference', ''),
                'error': result.get('error', '')
            }
            writer.writerow(row)


def main():
    """Main validation function"""
    # Print header
    print_header(TOLERANCE)

    # Load transactions
    print(f"\nLoading transactions from: {CSV_FILE}")
    transactions = load_transactions(CSV_FILE)
    print(f"Found {len(transactions)} transaction(s) to validate")

    # Initialize validator with tolerance
    validator = CryptoPaymentValidator(ALCHEMY_API_KEY, tolerance=TOLERANCE)

    # Validate each transaction
    results = []

    for idx, tx in enumerate(transactions, 1):
        # Print transaction details
        print_transaction_header(idx, len(transactions), tx)

        # Validate
        result = validator.validate_payment(
            chain=tx['chain'],
            tx_hash=tx['tx_hash'],
            recipient_address=tx['recipient_address'],
            expected_amount=float(tx['expected_amount']),
            currency='USDC'
        )

        # Add metadata
        result['chain_input'] = tx['chain'].lower()
        result['tx_hash_input'] = tx['tx_hash']
        result['recipient_input'] = tx['recipient_address']
        result['expected_amount_input'] = float(tx['expected_amount'])

        results.append(result)

        # Print result
        print_result(result)

    # Print summary
    print_summary(results)

    # Save results to CSV
    save_results_to_csv(results, OUTPUT_CSV)
    print(f"Results saved to: {OUTPUT_CSV}\n")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        print(f"\n✗ Error: {CSV_FILE} not found")
        print("Please ensure transactions.csv exists in the current directory\n")
    except KeyboardInterrupt:
        print("\n\nValidation interrupted by user\n")
    except Exception as e:
        print(f"\n✗ Unexpected error: {str(e)}\n")
