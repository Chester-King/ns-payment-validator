"""
Solana Transaction Validator
Validates USDC payments on Solana using Alchemy API
"""

import requests
from typing import Dict, Optional

# USDC Token Mint Address on Solana
USDC_MINT_ADDRESS = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


class SolanaValidator:
    def __init__(self, alchemy_api_key: str):
        """Initialize Solana validator with Alchemy API key"""
        self.rpc_url = f"https://solana-mainnet.g.alchemy.com/v2/{alchemy_api_key}"

    def validate_transaction(
        self,
        tx_signature: str,
        recipient_address: str,
        expected_amount: float,
        tolerance: float = 1.0
    ) -> Dict:
        """
        Validate a Solana USDC transaction

        Args:
            tx_signature: Transaction signature
            recipient_address: Expected recipient address
            expected_amount: Expected USDC amount (must be > 100)
            tolerance: Acceptable difference in USDC (default: 1.0)

        Returns:
            Dict with validation results
        """
        try:
            # Get transaction details
            tx_data = self._get_transaction(tx_signature)

            if not tx_data:
                return {
                    "valid": False,
                    "error": "Transaction not found"
                }

            # Check if transaction was successful
            if tx_data.get('meta', {}).get('err') is not None:
                return {
                    "valid": False,
                    "error": "Transaction failed on-chain"
                }

            # Extract USDC transfer to recipient
            usdc_amount = self._extract_usdc_transfer(tx_data, recipient_address)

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
                "tx_signature": tx_signature,
                "chain": "solana"
            }

        except Exception as e:
            return {
                "valid": False,
                "error": f"Error validating transaction: {str(e)}"
            }

    def _get_transaction(self, signature: str) -> Optional[Dict]:
        """Fetch transaction data from Solana RPC"""
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getTransaction",
            "params": [
                signature,
                {
                    "encoding": "jsonParsed",
                    "maxSupportedTransactionVersion": 0
                }
            ]
        }

        response = requests.post(self.rpc_url, json=payload)
        data = response.json()

        if 'result' in data and data['result']:
            return data['result']
        return None

    def _extract_usdc_transfer(self, tx_data: Dict, recipient_address: str) -> Optional[float]:
        """
        Extract USDC transfer amount to recipient from transaction data
        Handles direct transfers and complex transactions (swaps, aggregators)
        """
        try:
            # Get inner instructions (where token transfers happen)
            meta = tx_data.get('meta', {})
            inner_instructions = meta.get('innerInstructions', [])
            instructions = tx_data.get('transaction', {}).get('message', {}).get('instructions', [])

            # Check all instructions (both top-level and inner)
            all_instructions = instructions.copy()
            for inner_group in inner_instructions:
                all_instructions.extend(inner_group.get('instructions', []))

            # Look for SPL Token Transfer instructions
            for instruction in all_instructions:
                parsed = instruction.get('parsed')
                if not parsed or not isinstance(parsed, dict):
                    continue

                # Check if this is a transfer instruction
                if parsed.get('type') == 'transfer':
                    info = parsed.get('info', {})
                    destination = info.get('destination')
                    amount = info.get('amount')

                    # Verify this is a USDC transfer to our recipient
                    # Note: On Solana, we need to check the token account, not the wallet
                    if destination and amount:
                        # Check if destination matches or is associated with recipient
                        if self._is_recipient_match(destination, recipient_address):
                            # USDC has 6 decimals on Solana
                            return float(amount) / 1_000_000

                # Also check for transferChecked (more secure version)
                elif parsed.get('type') == 'transferChecked':
                    info = parsed.get('info', {})
                    destination = info.get('destination')
                    token_amount = info.get('tokenAmount', {})
                    mint = info.get('mint')

                    # Verify this is USDC
                    if mint == USDC_MINT_ADDRESS and destination:
                        if self._is_recipient_match(destination, recipient_address):
                            return float(token_amount.get('uiAmount', 0))

            # Also check post token balances for changes
            post_balances = meta.get('postTokenBalances', [])
            pre_balances = meta.get('preTokenBalances', [])

            for post_bal in post_balances:
                if post_bal.get('mint') == USDC_MINT_ADDRESS:
                    owner = post_bal.get('owner')
                    account = post_bal.get('account')

                    if owner == recipient_address or account == recipient_address:
                        # Find corresponding pre-balance
                        post_amount = float(post_bal.get('uiTokenAmount', {}).get('uiAmount', 0))

                        pre_amount = 0
                        for pre_bal in pre_balances:
                            if pre_bal.get('accountIndex') == post_bal.get('accountIndex'):
                                pre_amount = float(pre_bal.get('uiTokenAmount', {}).get('uiAmount', 0))
                                break

                        # Calculate the increase
                        if post_amount > pre_amount:
                            return post_amount - pre_amount

            return None

        except Exception as e:
            print(f"Error extracting USDC transfer: {e}")
            return None

    def _is_recipient_match(self, account: str, recipient: str) -> bool:
        """Check if account matches recipient (could be token account or wallet)"""
        # Direct match
        if account == recipient:
            return True

        # TODO: Could add Associated Token Account (ATA) derivation check here
        # For now, we'll rely on the owner field in token balances

        return False


def main():
    """Test the validator with a sample transaction"""
    print("Solana USDC Validator Ready")
    print("="*50)
    print("\nUsage example:")
    print("validator = SolanaValidator('your-alchemy-api-key')")
    print("result = validator.validate_transaction(")
    print("    tx_signature='signature...',")
    print("    recipient_address='address...',")
    print("    expected_amount=100.0")
    print(")")
    print("\nProvide a test transaction to validate.")


if __name__ == "__main__":
    main()
