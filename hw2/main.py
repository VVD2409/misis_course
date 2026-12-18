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
log_split = []

# Первоначально очищаем строки от лишних пробелов и символов
for line in LOG.strip().split("\n"):
    clean_line = line.strip()
    clean_line = clean_line.strip(" ").replace("—", "").replace("руб", "").replace("₽", "")
    if clean_line:
        log_split.append(clean_line)

# Создаем список для хранения кортежей (платящий, сумма, участники)
conclusions = []

# Обработка строк
for line in log_split:

    # Создаем список из слов в строке, приводим к нижнему регистру и убираем лишние символы
    correct_list = []
    for element in line.split():
        element = element.lower()
        element = element.strip(",:").strip()
        element = ALIASES.get(element, element)
        if element and element != "р":
            correct_list.append(element)

    # Определяем платящего
    payer = correct_list[0].split()[0]
    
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

    # Находим индекс, с которого начинаются участники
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

    # Находим причину трат
    reason = None
    parts = [part.strip() for part in line.split(",")]
    first_part = parts[0].split()

    if len(parts) > 1:
        second_part = parts[1].lower()

        # Если вторая часть не начинается с "на " или "все кроме ", то берем ее как причину
        if not second_part.startswith("на ") and not second_part.startswith("все кроме "):
            reason = parts[1]

        # Если вторая часть начинается с "на " или "все кроме ", то ищем причину в первой части
        else:
            for i, word in enumerate(first_part):
                # Если встречаем двоеточие или слово "за", то берем следующую часть как причину
                if ":" in word or word.lower() == "за":
                    if i + 1 < len(first_part):
                        reason  = first_part[i + 1]
                    break

    # Вариант если нет ":" и "за" в первой части, то ищем сумму и берем все слова между платящим и суммой как причину
    if reason is None:
        amount_start = None
        for index, word in enumerate(first_part):
            candidate = word.lower().replace("р", "").replace("₽", "").replace(".", "")
            if candidate.isdigit():
                amount_start = index
                break
        if amount_start is not None and amount_start > 1:
            candidate_desc = " ".join(first_part[1:amount_start]).strip()
            if candidate_desc:
                reason = candidate_desc

    # Создаем кортеж с результатами обработки строки
    conclusion_line = (payer, amount, participants, reason)

    # Добавляем кортеж в список, если его там еще нет, тем самым избегаем дублирования
    if conclusion_line not in conclusions:
        conclusions.append(conclusion_line)

# Задание 1 — Баланс людей (Словарь и форматирование строк) 
balances = {}

for payer, amount, participants, reason in conclusions:
    
    if payer not in balances:
        balances[payer] = 0
    
    balances[payer] += amount
    
    whole_part = amount // len(participants) # Целая часть доли
    residual = amount % len(participants) # Остаток, который нужно распределить
    
    for index, name in enumerate(sorted(participants)):
        
        if name not in balances:
            balances[name] = 0
        
        share = whole_part

        # Распределяем остаток по участникам, начиная с первого
        if index < residual:
            share += 1

        # Вычитаем долю из баланса участника
        balances[name] -= share

if sum(balances.values()) != 0:
    print("Не правильно рассчитано")
else:
    print("Задание 1. Баланс людей")
    for name, balance in sorted(balances.items(), key=lambda pair: pair[1]):
        if balance > 0:
            print(f"{name}: +{balance / 100:.2f} ₽")
        elif balance < 0:
            print(f"{name}: {balance / 100:.2f} ₽")
        else:
            print(f"{name}: 0.00 ₽")
    print("Плюс — вам должны, минус — вы должны.\n")
        
# Задание 2 — Кто ни разу не платил и кто участвовал во всех тратах
all_people = set(ALIASES.values())
payers = set()
never_paid = set()
people_in_all_expenses = set(conclusions[0][2])

for payer, amount, participants, reason in conclusions:
    
    payers.add(payer)

    # Обновляем множество людей, которые участвовали во всех тратах
    people_in_all_expenses &= set(participants)
    
# Определяем людей, которые ни разу не платили
never_paid = all_people - payers

print("Задание 2. Участие в расходах")
print(f"Ни разу не платили: {', '.join(sorted(never_paid)) if never_paid else 'Нет таких людей'}")
print(f"Участвовали во всех тратах: {', '.join(sorted(people_in_all_expenses)) if people_in_all_expenses else 'Нет таких людей'}\n")

# Задание 3 - Список переводов (Кортежи и сортировка)
transfers = []

balances_for_transf = balances.copy()

debetors = []
creditors = []

for name, value in balances_for_transf.items():
    if value > 0:
        creditors.append(name)
    elif value < 0:
        debetors.append(name)
        
transfers = []

while debetors and creditors:
    
    debetor = debetors[0]
    creditor = creditors[0]
    transfer = min(abs(balances_for_transf[debetor]), abs(balances_for_transf[creditor]))
    
    balances_for_transf[debetor] += transfer
    balances_for_transf[creditor] -= transfer
    
    transfers.append((debetor, creditor, transfer))
    
    if balances_for_transf[debetor] == 0:
        del debetors[0]
    if balances_for_transf[creditor] == 0:
        del creditors[0]
        
transfers = sorted(transfers)
        
if all(value == 0 for value in balances_for_transf.values()):

    # Формируем таблицу для вывода результатов
    print("Задание 3. Список переводов")
    if transfers:
        for debetor, creditor, transfer in transfers:
            print(f"{debetor} → {creditor} → {transfer / 100:.2f} ₽")
    else:
        print("Переводов не требуется.")
else:
    print("Ошибка в расчетах!")






    
    


  













    




    

    
                
                

    