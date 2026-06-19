from abc import ABC, abstractmethod

class VNPay:
    def execute_pay(self, acc, amt):
        print(f"[VNPay]: Kết nối {acc.acc_num}...")
        acc.withdraw(amt)
        print(f"-> Thành công {amt:,} VND. Số dư: {acc.balance:,} VND.")

class ViettelMoney:
    def execute_pay(self, acc, amt):
        print(f"[ViettelMoney]: Kết nối {acc.acc_num}...")
        acc.withdraw(amt)
        print(f"-> Thành công {amt:,} VND. Số dư: {acc.balance:,} VND.")

class BaseAcc(ABC):
    bank = "Vietcombank"

    def __init__(self, acc_num: str, name: str, bal: float = 0.0):
        if not self.validate(acc_num):
            raise ValueError("Số tài khoản phải đúng 10 chữ số!")
        self.acc_num = acc_num
        self.name = " ".join(name.strip().upper().split())
        self.__bal = bal

    @property
    def balance(self):
        return self.__bal

    def _up_bal(self, val: float):
        self.__bal = val

    @abstractmethod
    def deposit(self, amt: float): pass

    @abstractmethod
    def withdraw(self, amt: float): pass

    @staticmethod
    def validate(acc_num: str) -> bool:
        return isinstance(acc_num, str) and len(acc_num) == 10 and acc_num.isdigit()

    @classmethod
    def up_bank(cls, name: str):
        cls.bank = name

    def __add__(self, other):
        if isinstance(other, BaseAcc): return self.balance + other.balance
        return NotImplemented

    def __lt__(self, other):
        if isinstance(other, BaseAcc): return self.balance < other.balance
        return NotImplemented

class SavingsAcc(BaseAcc):
    def __init__(self, acc_num: str, name: str, bal: float = 0.0, rate: float = 0.05):
        super().__init__(acc_num, name, bal)
        self.rate = rate

    def deposit(self, amt: float):
        if amt <= 0: raise ValueError("Số tiền phải > 0")
        self._up_bal(self.balance + amt)

    def withdraw(self, amt: float):
        if amt <= 0: raise ValueError("Số tiền phải > 0")
        fee = amt * 0.02
        total = amt + fee
        if self.balance < total: raise ValueError("Không đủ số dư!")
        self._up_bal(self.balance - total)
        return fee

    def apply_rate(self):
        interest = self.balance * self.rate
        self._up_bal(self.balance + interest)
        return interest

class CreditAcc(BaseAcc):
    def __init__(self, acc_num: str, name: str, bal: float = 0.0, limit: float = 20000000.0):
        super().__init__(acc_num, name, bal)
        self.limit = limit

    def deposit(self, amt: float):
        if amt <= 0: raise ValueError("Số tiền phải > 0")
        self._up_bal(self.balance + amt)

    def withdraw(self, amt: float):
        if amt <= 0: raise ValueError("Số tiền phải > 0")
        if self.balance - amt < -self.limit:
            raise ValueError("Vượt quá hạn mức!")
        self._up_bal(self.balance - amt)

class PremiumMixin:
    def cashback(self, amt: float):
        return amt * 0.01 if amt > 5000000 else 0.0

class HybridAcc(SavingsAcc, PremiumMixin):
    def __init__(self, acc_num: str, name: str, bal: float = 0.0, rate: float = 0.05):
        super().__init__(acc_num, name, bal, rate)

    def deposit(self, amt: float):
        super().deposit(amt)
        cb = self.cashback(amt)
        if cb > 0:
            self._up_bal(self.balance + cb)
            return cb
        return 0.0

def pay(gateway, acc, amt: float):
    try:
        gateway.execute_pay(acc, amt)
    except AttributeError:
        print("Lỗi: Cổng không hợp lệ!")