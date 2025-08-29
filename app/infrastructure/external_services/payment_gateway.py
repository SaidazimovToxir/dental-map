import requests
import hashlib
import json
from typing import Dict, Any, Optional
from datetime import datetime
from app.config.settings import settings
from app.core.utils.logger import get_logger

logger = get_logger(__name__)

class ClickPayment:
    def __init__(self):
        self.service_id = settings.payment.click_service_id
        self.merchant_id = settings.payment.click_merchant_id
        self.secret_key = settings.payment.click_secret_key
        self.base_url = "https://api.click.uz/v2/merchant"

    def create_payment(self, amount: float, order_id: str, return_url: str = None) -> Dict[str, Any]:
        """Create payment link"""
        try:
            params = {
                'service_id': self.service_id,
                'merchant_id': self.merchant_id,
                'amount': amount,
                'transaction_param': order_id,
                'return_url': return_url or "https://yoursite.com/success"
            }
            
            # Generate sign
            params['sign'] = self._generate_sign(params)
            
            response = requests.post(f"{self.base_url}/invoice/create", json=params, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Click payment creation error: {e}")
            return {"error": str(e)}

    def check_payment_status(self, click_trans_id: str) -> Dict[str, Any]:
        """Check payment status"""
        try:
            params = {
                'service_id': self.service_id,
                'merchant_id': self.merchant_id,
                'click_trans_id': click_trans_id
            }
            
            params['sign'] = self._generate_sign(params)
            
            response = requests.post(f"{self.base_url}/payment/status", json=params, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Click status check error: {e}")
            return {"error": str(e)}

    def _generate_sign(self, params: Dict[str, Any]) -> str:
        """Generate signature for Click API"""
        sign_string = ""
        
        for key in sorted(params.keys()):
            if key != 'sign':
                sign_string += f"{params[key]}"
        
        sign_string += self.secret_key
        
        return hashlib.md5(sign_string.encode('utf-8')).hexdigest()

class PaymePayment:
    def __init__(self):
        self.merchant_id = settings.payment.payme_merchant_id
        self.secret_key = settings.payment.payme_secret_key
        self.endpoint = settings.payment.payme_endpoint

    def create_payment(self, amount: float, order_id: str, return_url: str = None) -> Dict[str, Any]:
        """Create payment link"""
        try:
            # Payme amount should be in tiyin (1 UZS = 100 tiyin)
            amount_tiyin = int(amount * 100)
            
            params = {
                'm': self.merchant_id,
                'a': amount_tiyin,
                'ac.order_id': order_id,
                'cr': return_url or "https://yoursite.com/success"
            }
            
            # Create payment URL
            payment_url = f"{self.endpoint}?" + "&".join([f"{k}={v}" for k, v in params.items()])
            
            return {
                "payment_url": payment_url,
                "amount": amount,
                "order_id": order_id
            }
            
        except Exception as e:
            logger.error(f"Payme payment creation error: {e}")
            return {"error": str(e)}

    def check_payment_status(self, transaction_id: str) -> Dict[str, Any]:
        """Check payment status via Payme API"""
        try:
            headers = {
                'Authorization': f'Paycom {self._encode_credentials()}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "method": "GetStatement",
                "params": {
                    "from": int((datetime.now().timestamp() - 86400) * 1000),  # Last 24 hours
                    "to": int(datetime.now().timestamp() * 1000)
                }
            }
            
            response = requests.post(
                "https://checkout.paycom.uz/api",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Payme status check error: {e}")
            return {"error": str(e)}

    def _encode_credentials(self) -> str:
        """Encode credentials for Payme"""
        import base64
        credentials = f"Paycom:{self.secret_key}"
        return base64.b64encode(credentials.encode()).decode()

class PaymentGatewayService:
    def __init__(self):
        self.click = ClickPayment()
        self.payme = PaymePayment()

    def create_payment(self, gateway: str, amount: float, order_id: str, **kwargs) -> Dict[str, Any]:
        """Create payment via specified gateway"""
        try:
            if gateway.lower() == 'click':
                return self.click.create_payment(amount, order_id, kwargs.get('return_url'))
            
            elif gateway.lower() == 'payme':
                return self.payme.create_payment(amount, order_id, kwargs.get('return_url'))
            
            else:
                return {"error": f"Unsupported payment gateway: {gateway}"}
                
        except Exception as e:
            logger.error(f"Payment creation error: {e}")
            return {"error": str(e)}

    def check_payment_status(self, gateway: str, transaction_id: str) -> Dict[str, Any]:
        """Check payment status"""
        try:
            if gateway.lower() == 'click':
                return self.click.check_payment_status(transaction_id)
            
            elif gateway.lower() == 'payme':
                return self.payme.check_payment_status(transaction_id)
            
            else:
                return {"error": f"Unsupported payment gateway: {gateway}"}
                
        except Exception as e:
            logger.error(f"Payment status check error: {e}")
            return {"error": str(e)}

    def process_webhook(self, gateway: str, webhook_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process webhook from payment gateway"""
        try:
            logger.info(f"Processing {gateway} webhook: {webhook_data}")
            
            if gateway.lower() == 'click':
                return self._process_click_webhook(webhook_data)
            
            elif gateway.lower() == 'payme':
                return self._process_payme_webhook(webhook_data)
            
            else:
                return {"error": f"Unsupported payment gateway: {gateway}"}
                
        except Exception as e:
            logger.error(f"Webhook processing error: {e}")
            return {"error": str(e)}

    def _process_click_webhook(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process Click webhook"""
        try:
            # Verify webhook signature
            if not self._verify_click_webhook(data):
                return {"error": "Invalid webhook signature"}
            
            transaction_id = data.get('click_trans_id')
            order_id = data.get('merchant_trans_id')
            amount = float(data.get('amount', 0))
            status = data.get('error', 0)  # 0 = success
            
            # Update payment in database
            from app.config.database import get_db_session
            from app.core.services.payment_service import PaymentService
            
            with get_db_session() as db:
                payment_service = PaymentService(db)
                
                # Find payment by order_id (assuming order_id is payment_id)
                payment = payment_service.get_by_id(int(order_id))
                
                if payment:
                    if status == 0:  # Success
                        payment_service.complete_payment(payment.id, transaction_id, data)
                        logger.info(f"Payment {payment.id} completed via Click")
                    else:
                        error_msg = data.get('error_note', 'Payment failed')
                        payment_service.fail_payment(payment.id, error_msg, str(status))
                        logger.error(f"Payment {payment.id} failed: {error_msg}")
            
            return {"status": "ok"}
            
        except Exception as e:
            logger.error(f"Click webhook processing error: {e}")
            return {"error": str(e)}

    def _process_payme_webhook(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process Payme webhook"""
        try:
            method = data.get('method')
            params = data.get('params', {})
            
            if method == 'CheckPerformTransaction':
                # Check if transaction can be performed
                return {"result": {"allow": True}}
            
            elif method == 'CreateTransaction':
                # Create transaction
                return {"result": {"create_time": int(datetime.now().timestamp() * 1000)}}
            
            elif method == 'PerformTransaction':
                # Perform transaction
                transaction_id = params.get('id')
                
                # Update payment status
                # Implementation similar to Click webhook
                
                return {"result": {"perform_time": int(datetime.now().timestamp() * 1000)}}
            
            return {"result": "ok"}
            
        except Exception as e:
            logger.error(f"Payme webhook processing error: {e}")
            return {"error": {"code": -32400, "message": str(e)}}

    def _verify_click_webhook(self, data: Dict[str, Any]) -> bool:
        """Verify Click webhook signature"""
        try:
            received_sign = data.get('sign_string', '')
            
            # Create verification string
            params = {k: v for k, v in data.items() if k != 'sign_string'}
            expected_sign = self.click._generate_sign(params)
            
            return received_sign == expected_sign
            
        except Exception as e:
            logger.error(f"Click webhook verification error: {e}")
            return False

# Global payment gateway service
payment_gateway = PaymentGatewayService()