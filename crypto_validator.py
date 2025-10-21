"""
Unified Crypto Payment Validator
Validates USDC payments across Ethereum, Base, and Solana chains
"""

from typing import Dict
from ethfetch import EthereumValidator
from basefetch import BaseValidator
from solanafetch import SolanaValidator


class CryptoPaymentValidator:
    """
    Unified validator for USDC payments across multiple chains

    Supports:
    - Ethereum
    - Base
    - Solana
    """

    def __init__(self, alchemy_api_key: str, tolerance: float = 1.0):
        """
        Initialize validator with Alchemy API key

        Args:
            alchemy_api_key: Your Alchemy API key
            tolerance: Acceptable difference in USDC (default: 1.0)
        """
        self.alchemy_api_key = alchemy_api_key
        self.tolerance = tolerance

        # Initialize chain-specific validators
        self.validators = {
            'ethereum': EthereumValidator(alchemy_api_key),
            'base': BaseValidator(alchemy_api_key),
            'solana': SolanaValidator(alchemy_api_key)
        }

    def validate_payment(
        self,
        chain: str,
        tx_hash: str,
        recipient_address: str,
        expected_amount: float,
        currency: str = "USDC"
    ) -> Dict:
        """
        Validate a crypto payment transaction

        Args:
            chain: Blockchain network ('ethereum', 'base', 'solana')
            tx_hash: Transaction hash/signature
            recipient_address: Expected recipient wallet address
            expected_amount: Expected payment amount (>100 USDC)
            currency: Expected currency (always 'USDC')

        Returns:
            Dict containing validation results:
            {
                'valid': bool,
                'recipient': str,
                'currency': str,
                'received_amount': float,
                'expected_amount': float,
                'amount_difference': float,
                'tx_hash': str,
                'chain': str,
                'error': str (only if invalid)
            }
        """
        # Validate inputs
        if currency.upper() != "USDC":
            return {
                "valid": False,
                "error": f"Unsupported currency: {currency}. Only USDC is supported."
            }

        if expected_amount <= 100:
            return {
                "valid": False,
                "error": f"Expected amount must be greater than 100 USDC. Got: {expected_amount}"
            }

        chain = chain.lower()

        # Check if chain is supported
        if chain not in self.validators:
            return {
                "valid": False,
                "error": f"Unsupported chain: {chain}. Supported chains: {', '.join(self.validators.keys())}"
            }

        # Validate transaction using appropriate validator
        validator = self.validators[chain]
        result = validator.validate_transaction(tx_hash, recipient_address, expected_amount, self.tolerance)

        return result

    def get_supported_chains(self):
        """Return list of supported blockchain networks"""
        return list(self.validators.keys())


def main():
    """Example usage"""
    print("="*60)
    print("UNIFIED CRYPTO PAYMENT VALIDATOR")
    print("="*60)
    print("\nSupported Chains:")
    print("  - Ethereum")
    print("  - Base")
    print("  - Solana")
    print("\nSupported Currency: USDC")
    print("\nUsage Example:")
    print("-"*60)
    print("""
from crypto_validator import CryptoPaymentValidator

# Initialize validator
validator = CryptoPaymentValidator(alchemy_api_key='your-key')

# Validate a payment
result = validator.validate_payment(
    chain='ethereum',
    tx_hash='0x...',
    recipient_address='0x...',
    expected_amount=100.0,
    currency='USDC'
)

if result['valid']:
    print(f"Payment valid! Received {result['received_amount']} USDC")
else:
    print(f"Payment invalid: {result['error']}")
""")
    print("="*60)


if __name__ == "__main__":
    main()
