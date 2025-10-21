"""
Ethereum Transaction Validator
Validates USDC payments on Ethereum using Alchemy API
"""

import os
from web3 import Web3
from typing import Dict, Optional

# USDC Contract Address on Ethereum (mainnet)
USDC_CONTRACT_ADDRESS = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"

# ERC20 Transfer Event Signature
TRANSFER_EVENT_SIGNATURE = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"


class EthereumValidator:
    def __init__(self, alchemy_api_key: str):
        """Initialize Ethereum validator with Alchemy API key"""
        self.alchemy_url = f"https://eth-mainnet.g.alchemy.com/v2/{alchemy_api_key}"
        self.w3 = Web3(Web3.HTTPProvider(self.alchemy_url))

    def validate_transaction(
        self,
        tx_hash: str,
        recipient_address: str,
        expected_amount: float,
        tolerance: float = 1.0
    ) -> Dict:
        """
        Validate an Ethereum USDC transaction

        Args:
            tx_hash: Transaction hash
            recipient_address: Expected recipient address
            expected_amount: Expected USDC amount (must be > 100)
            tolerance: Acceptable difference in USDC (default: 1.0)

        Returns:
            Dict with validation results
        """
        try:
            # Get transaction receipt
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)

            if not receipt:
                return {
                    "valid": False,
                    "error": "Transaction not found"
                }

            # Check if transaction was successful
            if receipt['status'] != 1:
                return {
                    "valid": False,
                    "error": "Transaction failed on-chain"
                }

            # Normalize recipient address
            recipient_address = Web3.to_checksum_address(recipient_address.lower())

            # Find USDC transfer to recipient
            usdc_amount = self._extract_usdc_transfer(receipt, recipient_address)

            if usdc_amount is None:
                return {
                    "valid": False,
                    "error": "No USDC transfer found to recipient"
                }

            # Validate amount (within tolerance)
            amount_valid = abs(usdc_amount - expected_amount) <= tolerance

            return {
                "valid": amount_valid,
                "recipient": recipient_address,
                "currency": "USDC",
                "received_amount": usdc_amount,
                "expected_amount": expected_amount,
                "amount_difference": usdc_amount - expected_amount,
                "tx_hash": tx_hash,
                "chain": "ethereum"
            }

        except Exception as e:
            return {
                "valid": False,
                "error": f"Error validating transaction: {str(e)}"
            }

    def _extract_usdc_transfer(self, receipt, recipient_address: str) -> Optional[float]:
        """
        Extract USDC transfer amount to recipient from transaction logs
        Handles direct transfers and complex transactions (swaps, aggregators)
        """
        usdc_contract = Web3.to_checksum_address(USDC_CONTRACT_ADDRESS)

        for log in receipt['logs']:
            # Check if this is a USDC transfer event
            if (log['address'].lower() == usdc_contract.lower() and
                len(log['topics']) >= 3 and
                '0x' + log['topics'][0].hex() == TRANSFER_EVENT_SIGNATURE):

                # Decode transfer recipient (topic[2])
                log_recipient = Web3.to_checksum_address('0x' + log['topics'][2].hex()[-40:])

                # Check if recipient matches
                if log_recipient.lower() == recipient_address.lower():
                    # Decode amount (USDC has 6 decimals)
                    amount_raw = int(log['data'].hex(), 16)
                    amount_usdc = amount_raw / 1_000_000
                    return amount_usdc

        return None


def main():
    """Test the validator with a sample transaction"""
    # Get Alchemy API key from environment
    api_key = os.getenv("ALCHEMY_API_KEY")

    if not api_key:
        print("Error: ALCHEMY_API_KEY environment variable not set")
        print("Please set it with: export ALCHEMY_API_KEY='your-api-key'")
        return

    # Initialize validator
    validator = EthereumValidator(api_key)

    # Example usage (replace with actual values)
    print("Ethereum USDC Validator Ready")
    print("="*50)
    print("\nUsage example:")
    print("result = validator.validate_transaction(")
    print("    tx_hash='0x...',")
    print("    recipient_address='0x...',")
    print("    expected_amount=100.0")
    print(")")
    print("\nProvide a test transaction to validate.")


if __name__ == "__main__":
    main()
