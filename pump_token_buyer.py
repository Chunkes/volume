#!/usr/bin/env python3
"""
PumpPortal Token Buyer
Программа для покупки токенов через PumpPortal API
"""

import requests
from solders.transaction import VersionedTransaction
from solders.keypair import Keypair
from solders.commitment_config import CommitmentLevel
from solders.rpc.requests import SendVersionedTransaction
from solders.rpc.config import RpcSendTransactionConfig

# =============================================================================
# КОНФИГУРАЦИЯ - ИЗМЕНИТЕ ЭТИ ЗНАЧЕНИЯ
# =============================================================================

# Адрес токена для покупки (contract address)
TOKEN_MINT = "2TP9pXZeNFu1wbUot3g4Z3LR4RRy28iZ47NY9Sc4DdTo"

# Ваш приватный ключ кошелька в формате base58
PRIVATE_KEY = "31XNQstC5xaTcT2fJ1b84USj9oHxAScwKcdWV2bj24XLv3fhhQDcpApyLEd5pu6cEjaMpcUWp1tkZQQ5sFBuJoDZ"

# RPC endpoint
RPC_ENDPOINT = "https://sleek-summer-vineyard.solana-mainnet.quiknode.pro/756a194d16dd3bdf068506b186b8df3a7cad96c7/"

# Параметры торговли
SOL_AMOUNT = 0.0001          # Сумма в SOL для покупки
SLIPPAGE = 10               # Проскальзывание в процентах
PRIORITY_FEE = 0.00001       # Приоритетная комиссия
POOL = "auto"               # Пул для торговли

# =============================================================================

def get_public_key_from_private(private_key_base58):
    """Получить публичный ключ из приватного"""
    try:
        keypair = Keypair.from_base58_string(private_key_base58)
        return str(keypair.pubkey())
    except Exception as e:
        print(f"❌ Ошибка при получении публичного ключа: {e}")
        return None

def create_buy_transaction(public_key, token_mint, amount_sol):
    """Создать транзакцию покупки через PumpPortal API"""
    url = "https://pumpportal.fun/api/trade-local"
    
    payload = {
        "publicKey": public_key,
        "action": "buy",
        "mint": token_mint,
        "amount": amount_sol,
        "denominatedInSol": "true",
        "slippage": SLIPPAGE,
        "priorityFee": PRIORITY_FEE,
        "pool": POOL
    }
    
    print(f"📤 Отправка запроса на создание транзакции...")
    print(f"   Токен: {token_mint}")
    print(f"   Сумма: {amount_sol} SOL")
    print(f"   Кошелек: {public_key}")
    
    try:
        response = requests.post(url, data=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ Транзакция успешно создана")
            return response.content
        else:
            print(f"❌ Ошибка создания транзакции: {response.status_code}")
            print(f"   Ответ: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка сети при создании транзакции: {e}")
        return None

def send_transaction(transaction_bytes, private_key_base58):
    """Подписать и отправить транзакцию"""
    try:
        # Создать keypair из приватного ключа
        keypair = Keypair.from_base58_string(private_key_base58)
        
        # Десериализовать транзакцию
        tx = VersionedTransaction.from_bytes(transaction_bytes)
        
        # Подписать транзакцию - правильный способ для solders
        signed_tx = VersionedTransaction(tx.message, [keypair])
        
        # Настройки отправки - используем Processed для скорости
        commitment = CommitmentLevel.Processed
        config = RpcSendTransactionConfig(
            preflight_commitment=commitment,
            skip_preflight=True  # Пропускаем проверки для скорости
        )
        tx_payload = SendVersionedTransaction(signed_tx, config)
        
        print(f"📤 Отправка транзакции в сеть...")
        
        # Отправить транзакцию
        response = requests.post(
            url=RPC_ENDPOINT,
            headers={"Content-Type": "application/json"},
            data=tx_payload.to_json(),
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'result' in result:
                tx_signature = result['result']
                print(f"✅ Транзакция отправлена успешно!")
                print(f"🔗 Подпись транзакции: {tx_signature}")
                print(f"🌐 Solscan: https://solscan.io/tx/{tx_signature}")
                return tx_signature
            else:
                print(f"❌ Ошибка в ответе RPC: {result}")
                return None
        else:
            print(f"❌ Ошибка отправки транзакции: {response.status_code}")
            print(f"   Ответ: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка при обработке транзакции: {e}")
        return None

def buy_token():
    """Основная функция покупки токена"""
    print("🚀 Запуск покупки токена через PumpPortal...")
    print("=" * 50)
    
    # Проверка конфигурации
    if TOKEN_MINT == "Введите_адрес_токена_здесь":
        print("❌ Ошибка: Необходимо указать адрес токена в переменной TOKEN_MINT")
        return False
        
    if PRIVATE_KEY == "Введите_ваш_приватный_ключ_здесь":
        print("❌ Ошибка: Необходимо указать приватный ключ в переменной PRIVATE_KEY")
        return False
    
    # Получить публичный ключ
    public_key = get_public_key_from_private(PRIVATE_KEY)
    if not public_key:
        return False
    
    # Создать транзакцию
    transaction_bytes = create_buy_transaction(public_key, TOKEN_MINT, SOL_AMOUNT)
    if not transaction_bytes:
        return False
    
    # Отправить транзакцию
    tx_signature = send_transaction(transaction_bytes, PRIVATE_KEY)
    if tx_signature:
        print("\n🎉 Покупка завершена успешно!")
        return True
    else:
        print("\n❌ Покупка не удалась")
        return False

if __name__ == "__main__":
    try:
        success = buy_token()
        if success:
            print("\n✅ Программа завершена успешно")
        else:
            print("\n❌ Программа завершена с ошибкой")
    except KeyboardInterrupt:
        print("\n⚠️ Программа прервана пользователем")
    except Exception as e:
        print(f"\n💥 Неожиданная ошибка: {e}")
