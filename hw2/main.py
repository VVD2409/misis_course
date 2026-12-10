# === ВАРИАНТ ===
# ДЗ2 · вариант для: VVD2409
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Саша заплатил 7 680 руб за баню, на всех
Поля — 2285р, караоке, все кроме полины, Ани и Саши
sasha: фрукты 4 191 ₽, на Лену, Григория, Полину
Анна — 3 895 р, квест, все кроме Поли, Елены
Александр — 2 827.00, кафе, все кроме Саши, Елены
Анна: кофе 5 772.75₽, на Лену, Анну, Гришу, Полину
Гриша — 2 285.50, мороженое, все кроме Александра, Полины
polya: завтрак 3 233.68р, на Сашу, Григория, Анну
Поля заплатила 2210.00р за парковку, на всех
Поля — 2 758 ₽, кино, все кроме Александра, Ани, Лены
Александр заплатил 7 680 ₽ за баню, на всех
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "александр": "Александр", "саша": "Александр", "александра": "Александр",
    "сашу": "Александр", "саши": "Александр", "sasha": "Александр",
    "анна": "Анна", "аня": "Анна", "анну": "Анна", "аню": "Анна",
    "анны": "Анна", "ани": "Анна", "anya": "Анна",
    "григорий": "Григорий", "гриша": "Григорий", "григория": "Григорий",
    "гришу": "Григорий", "гриши": "Григорий", "grisha": "Григорий",
    "елена": "Елена", "лена": "Елена", "елену": "Елена", "лену": "Елена",
    "елены": "Елена", "лены": "Елена", "lena": "Елена",
    "полина": "Полина", "поля": "Полина", "полину": "Полина",
    "полю": "Полина", "полины": "Полина", "поли": "Полина", "polya": "Полина",
}
# === КОНЕЦ ВАРИАНТА ===

# Разбиваем журнал на строки
log_split = LOG.strip().split("\n")

# Создаем список для хранения кортежей (платящий, сумма, участники)
conclusions = []

# Обработка строк
for line in log_split:

    # Первоначальная обработка строк
    line = line.replace(",", "").replace(":", "").replace("—", "") 
    line = line.replace("руб", "").replace("₽", "")


    # Создаем список из слов в строке, приводим к нижнему регистру и убираем лишние символы
    correct_list = []
    for element in line.split():
        element = element.lower()
        element = element.strip()
        element = ALIASES.get(element, element)
        if element:
            correct_list.append(element)

    # Определяем платящего
    payer = correct_list[0].split()[0]
    payer = payer.rstrip(":")
    payer = ALIASES.get(payer, payer)
    
    # Определяем сумму из строки 
    amount_parts = []
    for word in correct_list:
        candidate = word.replace("р", "").replace(".", "")
        if candidate.isdigit():
            amount_parts.append(word)
    amount_text = "".join(amount_parts)
    amount_text = amount_text.replace("р","")
    amount_split = amount_text.split(".")

    # Определяем сумму в копейках
    if len(amount_split) > 1:
        if len(amount_split[1]) == 1:
            amount_split[1] += '0'
        amount = int("".join(amount_split))
    else:
        amount = int("".join(amount_split))
        amount = amount * 100

    for index, part in enumerate(correct_list):
        if part.lower().startswith('на') or part.lower().startswith('кроме'):
            participants_start = index
            break

    # Определяем участников из строки
    participants_list = correct_list[participants_start:]

    # Находим людей на кого сумма была потрачена и создаем множество участников
    all_people = set(ALIASES.values())
    participants = set()

    # Определяем участников в зависимости от ключевых слов "всех" и "кроме"
    if 'всех' in participants_list:
        participants = all_people
    elif 'кроме' in participants_list:
        outcasts = set()
        for name in participants_list:
            if name in ALIASES.values():
                outcasts.add(name)
        participants = all_people - outcasts
    else:
        for name in participants_list:
            if name in ALIASES.values():
                participants.add(name)
            
    conclusion_line = (payer, amount, participants)

    # Создаем кортеж из суммы, платящего и должников
    if conclusion_line not in conclusions:
        conclusions.append(conclusion_line)

# Задание 1 — Баланс людей (Словарь и форматирование строк) 
balances = {}

for payer, amount, participants in conclusions:
    
    if payer not in balances:
        balances[payer] = 0
    
    balances[payer] += amount
    
    whole_part = amount // len(participants)
    residual = amount % len(participants)
    
    for index, name in enumerate(sorted(participants)):
        
        if name not in balances:
            balances[name] = 0
        
        share = whole_part
        
        if index < residual:
            share += 1
            
        balances[name] -= share

if sum(balances.values()) != 0:
    print("Не правильно рассчитано")
else:
    rows = []
    for name, amount in sorted(balances.items()):
        rubles, kopecks = divmod(abs(amount), 100)
        sign = "-" if amount < 0 else "+" if amount > 0 else ""
        formatted_amount = f"{sign}{rubles:,}".replace(",", " ") + f",{kopecks:02d} ₽"
        rows.append((name, formatted_amount))

    name_width = max(len("Участник"), *(len(name) for name, _ in rows))
    amount_width = max(len("Баланс"), *(len(amount) for _, amount in rows))
    separator = f"+-{'-' * name_width}-+-{'-' * amount_width}-+"

    print("Задание 1. Баланс людей")
    print(separator)
    print(f"| {'Участник':<{name_width}} | {'Баланс':>{amount_width}} |")
    print(separator)
    for name, amount in rows:
        print(f"| {name:<{name_width}} | {amount:>{amount_width}} |")
    print(separator)
    print("Плюс — вам должны, минус — вы должны.\n")
        
# Задание 2 — Кто ни разу не платил и кто участвовал во всех тратах
all_people = set()
payers = set()
never_paid = set()
people_in_all_expenses = set(conclusions[0][2])

for payer, amount, participants in conclusions:
    
    payers.add(payer)
    
    for name in participants:
        all_people.add(name)
    
    people_in_all_expenses &= set(participants)
    
never_paid = all_people - payers

rows = [
    ("Ни разу не платили", ", ".join(sorted(never_paid)) or "Нет"),
    ("Были во всех тратах", ", ".join(sorted(people_in_all_expenses)) or "Нет"),
]
category_width = max(len("Категория"), *(len(category) for category, _ in rows))
people_width = max(len("Участники"), *(len(people) for _, people in rows))
separator = f"+-{'-' * category_width}-+-{'-' * people_width}-+"

print("Задание 2. Участие в расходах")
print(separator)
print(f"| {'Категория':<{category_width}} | {'Участники':<{people_width}} |")
print(separator)
for category, people in rows:
    print(f"| {category:<{category_width}} | {people:<{people_width}} |")
print(separator + "\n")


    
    


  













    




    

    
                
                

    