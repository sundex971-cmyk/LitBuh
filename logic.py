import datetime
from decimal import Decimal, InvalidOperation

import storage


def delete_category(category):
    data = storage.load_file()

    category_items = [
        item for item in data if item["category"] == category
    ]

    if not category_items:
        print(f"Категория '{category}' не найдена.")
        return

    total = sum(Decimal(item["amount"]) for item in category_items)

    if total > 0:
        response = input(
            f"Вы уверены, что хотите удалить категорию '{category}' "
            f"с расходами на сумму {total}? (да/нет) "
        ).strip().lower()

        if response != "да":
            print("Удаление отменено.")
            return

    new_data = [
        item for item in data if item["category"] != category
    ]

    storage.save_file(new_data)
    print(f"Категория '{category}' удалена.")


def add_expense(category, amount):
    if not category:
        print("Категория не может быть пустой.")
        return
    data = storage.load_file()
    try:
        if Decimal(amount) < Decimal(0.00):
            print("Сумма расхода не может быть отрицательной.")
            return
        new_expense = {
            "category": category,
            "amount": str(Decimal(amount)),
            "date": datetime.date.today().isoformat()
        }

        data.append(new_expense)
    except InvalidOperation:
        print("Некорректная сумма. Пожалуйста, введите число.")
        return
    storage.save_file(data)


def show_expenses():
    data = storage.load_file()

    if not data:
        print("Расходов пока нет.")
        return

    print()
    print("Расходы:\n")
    print(f"{'Категория':<20} {'Сумма':>10} {'Дата':<12}")
    print("-" * 44)

    for item in data:
        print(
            f"{item['category']:<20} "
            f"{Decimal(item['amount']):>10} "
            f"{item['date']:<12}"
        )


def clear_expenses():
    response = input(
        "Вы уверены, что хотите удалить все расходы? (да/нет)").strip().lower()
    if response == "да":
        storage.save_file([])
        print("Все расходы удалены.")
    else:
        print("Операция отменена.")


def expenses_by_category(category):
    data = storage.load_file()
    if not data:
        print("Расходов пока нет.")
        return

    total = Decimal("0")
    found = False

    for item in data:
        if item["category"] == category:
            total += Decimal(item["amount"])
            found = True

    if not found:
        print(f"Категория '{category}' не найдена.")
        return

    print()
    print("Расходы по категории:\n")
    print(f"{'Категория':<20} {'Сумма':>10}")
    print("-" * 32)
    print(f"{category:<20} {total:>10}")


def expenses_for_month():
    data = storage.load_file()
    if not data:
        print("Расходов пока нет.")
        return

    today = datetime.date.today()
    found = False

    print()
    print("Расходы за этот месяц:\n")
    print(f"{'Категория':<20} {'Сумма':>10} {'Дата':<12}")
    print("-" * 44)

    for item in data:
        try:
            item_date = datetime.date.fromisoformat(item["date"])
        except ValueError:
            continue  # пропускаем некорректные даты

        if item_date.year == today.year and item_date.month == today.month:
            print(
                f"{item['category']:<20} "
                f"{Decimal(item['amount']):>10} "
                f"{item_date.isoformat():<12}"
            )
            found = True

    if not found:
        print("Расходов за текущий месяц нет.")


def top_expenses(n):
    data = storage.load_file()
    if not data:
        print("Расходов пока нет.")
        return

    sorted_data = sorted(data, key=lambda x: Decimal(x["amount"]),
                         reverse=True)
    top_n = sorted_data[:n]

    print()
    print(f"Топ {n} расходов:\n")
    print(f"{'Категория':<20} {'Сумма':>10} {'Дата':<12}")
    print("-" * 44)

    for item in top_n:
        print(
            f"{item['category']:<20} "
            f"{Decimal(item['amount']):>10} "
            f"{item['date']:<12}"
        )


def show_menu():
    print("""
    Добро пожаловать в приложение для учета расходов! Выберите действие:
    1. Добавить расход
    2. Удалить категорию
    3. Показать все расходы
    4. Показать расходы по категории
    5. Показать расходы за последний месяц
    6. Показать топ N расходов
    7. Очистить все расходы
    8. Выйти из приложения
    """)
    while True:
        choice = input("> ").strip()
        match choice:
            case "1":
                category = input("Введите категорию расхода: ").strip()
                amount = input("Введите сумму расхода: ").strip()
                add_expense(category, amount)
            case "2":
                category = input(
                    "Введите название категории для удаления: ").strip()
                delete_category(category)
            case "3":
                show_expenses()
            case "4":
                category = input("Введите название категории: ").strip()
                expenses_by_category(category)
            case "5":
                expenses_for_month()
            case "6":
                try:
                    n = int(input("Введите количество топ расходов: ").strip())
                    if n >= 1:
                        top_expenses(n)
                    else:
                        print("Пожалуйста, введите "
                              "положительное ненулевое число.")
                except ValueError:
                    print("Некорректное число. "
                          "Пожалуйста, введите целое число.")
                    continue
            case "7":
                clear_expenses()
            case "8":
                print("Спасибо за использование приложения! До свидания!")
                break
            case _:
                print(
                    "Неверный выбор. Пожалуйста, выберите действие от 1 до 8.")
