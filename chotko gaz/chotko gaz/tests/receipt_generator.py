from datetime import datetime

class ReceiptGenerator:
    def __init__(self, items, discount_pct=0, tax_pct=20, payment_method="Наличные"):
        self.validate_input(items, discount_pct)
        self.items = items
        self.discount_pct = discount_pct
        self.tax_pct = tax_pct
        self.payment_method = payment_method

    def validate_input(self, items, discount):
        if not items:
            raise ValueError("Корзина пуста")
        if discount > 50:
            raise ValueError("Скидка не может быть более 50%")
        for item in items:
            if item['price'] < 0 or item['quantity'] <= 0:
                raise ValueError("Некорректная цена или количество")

    def calculate_totals(self):
        subtotal = sum(item['price'] * item['quantity'] for item in self.items)
        discount_amount = round(subtotal * (self.discount_pct / 100), 2)
        total_no_tax = subtotal - discount_amount
        tax_amount = round(total_no_tax * (self.tax_pct / 100), 2)
        total_final = total_no_tax + tax_amount
        
        return {
            "subtotal": subtotal,
            "discount": discount_amount,
            "total_no_tax": total_no_tax,
            "tax": tax_amount,
            "total": total_final
        }

    def generate_text_receipt(self):
        totals = self.calculate_totals()
        now = datetime.now().strftime("%d.%m.%Y %H:%M")
        
        lines = [
            "СПОРТИВНЫЙ КОМПЛЕКС \"ОЛИМПИЯ\"",
            f"Дата: {now}    Чек №: 2041",
            "-" * 41,
            f"{'Услуга':<20} {'Кол-во':<7} {'Цена':<7} {'Сумма'}",
        ]
        
        for item in self.items:
            sum_item = item['price'] * item['quantity']
            lines.append(f"{item['name'][:19]:<20} {item['quantity']:<7} {item['price']:<7} {sum_item}")
            
        lines.extend([
            "-" * 41,
            f"Подытог: {totals['subtotal']:>31}",
            f"Скидка ({self.discount_pct}%): {f'-{totals.get('discount')}':>27}",
            f"Итого без НДС: {totals['total_no_tax']:>26}",
            f"НДС ({self.tax_pct}%): {totals['tax']:>29}",
            "=" * 41,
            f"К ОПЛАТЕ: {totals['total']:>26.2f} ₽",
            f"Способ оплаты: {self.payment_method}",
            "Спасибо за визит!",
            "=" * 41
        ])
        return "\n".join(lines)
