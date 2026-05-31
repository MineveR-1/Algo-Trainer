import json
import tkinter as tk
from tkinter import font

from hints import LEVEL_HINTS

window = tk.Tk()
window.geometry("1300x950")
window.resizable(False, False)
window.title("Algo-Trainer")

# ІГРОВИЙ ЕКРАН
game_frame = tk.Frame(window)

# 1. Гра
left_frame = tk.Frame(game_frame)
left_frame.pack(side="left", padx=20, pady=20)

# 2. Панель навігації
navigation_frame = tk.Frame(
    game_frame,
    highlightbackground="#d3d3d3",
    highlightthickness=2
)
navigation_frame.pack(side="right", fill="y", padx=(0, 20), pady=20)

# 3. Довідники
right_frame = tk.Frame(game_frame)
right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

FIELD_WIDTH = 490
FIELD_HEIGHT = 490

with open("levels.json", "r") as file:
    all_levels = json.load(file)

levels = list(all_levels.values())

CURRENT_LEVEL = 0
RESPAWN_TIME = 1500

canvas = tk.Canvas(left_frame, width=FIELD_WIDTH, height=FIELD_HEIGHT, bg="white")
canvas.pack()

level_playing_now = tk.Label(canvas, text=f"Рівень №{CURRENT_LEVEL + 1}", font=("Fira Code", 14, "bold"), bg="white")
level_playing_now.place(x=190, y=5)

level_doc_frame = tk.LabelFrame(right_frame, text=" Завдання ", font=("Fira Code", 16, "bold"), padx=20, pady=20)
level_doc_frame.pack(fill="both", expand=True)

level_doc_label = tk.Label(level_doc_frame, text="", font=("Fira Code", 14), justify="left", wraplength=480)
level_doc_label.pack(anchor="nw")

doc_frame = tk.LabelFrame(right_frame, text=" Загальна інформація ", font=("Fira Code", 16, "bold"), padx=20, pady=20)
doc_frame.pack(fill="both", expand=True)

text_label = tk.Label(left_frame, text="Введіть команду:", font=("Fira Code", 18))
text_label.pack(pady=5)

warn_label = tk.Label(left_frame, font=("Fira Code", 14), fg="red", wraplength=400)
warn_label.pack()

input_field = tk.Text(left_frame, font=("Fira Code", 16), height=10, width=30)
input_field.pack(pady=15)

code_font = font.Font(family="Fira Code", size=16)
tab_width = code_font.measure("    ")
input_field.configure(tabs=(tab_width,))

intellisense_box = tk.Listbox(input_field)

top_text = """
Доступні команди (натисніть, щоб додати):"""
tk.Label(doc_frame, text=top_text, font=("Fira Code", 14), justify="left").pack(anchor="nw")

commands_info = [
    ("move_up()", "— рух вгору"),
    ("move_down()", "— рух вниз"),
    ("move_left()", "— рух ліворуч"),
    ("move_right()", "— рух праворуч"),
]

for cmd, desc in commands_info:
    row_frame = tk.Frame(doc_frame)
    row_frame.pack(anchor="nw", padx=10)

    # Клікабельний текст команди (синій колір, жирний шрифт, курсор-рука)
    cmd_lbl = tk.Label(row_frame, text=cmd, font=("Fira Code", 14, "bold"), fg="#0052cc", cursor="hand2")
    cmd_lbl.pack(side="left")

    # Звичайний текст опису команди
    desc_lbl = tk.Label(row_frame, text=f" {desc}", font=("Fira Code", 14))
    desc_lbl.pack(side="left")

    # Прив'язуємо клік лівою кнопкою миші (<Button-1>) до нашої функції
    # Використовуємо c=cmd, щоб кожна кнопка запам'ятала саме свою команду в циклі
    cmd_lbl.bind("<Button-1>", lambda event, c=cmd: input_command(c))

# 3. Нижня частина звичайного тексту
bottom_text = """
Підказка: 
Усі алгоритми виконуються послідовно.
Ви можете використовувати стандартні
цикли Python (for, while) для оптимізації!"""
tk.Label(doc_frame, text=bottom_text, font=("Fira Code", 14), justify="left").pack(anchor="nw")

STEP_LENGTH = 50
OFFSET = 20


def calculate_coords(row, col):
    x0 = STEP_LENGTH * col + OFFSET
    y0 = STEP_LENGTH * row + OFFSET

    x1 = STEP_LENGTH * col + (STEP_LENGTH + OFFSET)
    y1 = STEP_LENGTH * row + (STEP_LENGTH + OFFSET)

    return x0, y0, x1, y1


def render_map():
    robot = None
    robot_coords = None
    finish_coords = None
    walls = []

    for row in range(9):
        for col in range(9):
            if levels[CURRENT_LEVEL][row][col] == 6:
                # print(f"This index {col} in row {row} is {levels[current_level][row][col]} - starting position.")
                x0, y0, x1, y1 = calculate_coords(row, col)

                canvas.create_rectangle(x0, y0, x1, y1, fill="white", outline="light gray")
                robot = canvas.create_rectangle(x0, y0, x1, y1, fill="blue")

                robot_coords = canvas.coords(robot)

            elif levels[CURRENT_LEVEL][row][col] == 7:
                # print(f"This index {col} in row {row} is {levels[current_level][row][col]} - FINISH position.")
                x0, y0, x1, y1 = calculate_coords(row, col)

                finish_line = canvas.create_rectangle(x0, y0, x1, y1, fill="green")

                finish_coords = canvas.coords(finish_line)

            elif levels[CURRENT_LEVEL][row][col] == 1:
                # print(f"This index {col} in row {row} is {levels[current_level][row][col]} - WALL position.")
                x0, y0, x1, y1 = calculate_coords(row, col)

                wall = canvas.create_rectangle(x0, y0, x1, y1, fill="red")

                wall_coords = canvas.coords(wall)

                walls.append(wall_coords)

            elif levels[CURRENT_LEVEL][row][col] == 0:
                # print(f"This index {col} in row {row} is {levels[current_level][row][col]} - BLANK position.")
                x0, y0, x1, y1 = calculate_coords(row, col)

                canvas.create_rectangle(x0, y0, x1, y1, fill="white", outline="light gray")

    canvas.tag_raise(robot)
    return robot, robot_coords, finish_coords, walls


robot, robot_coords, finish_coords, walls = render_map()

commands_queue = []


def move_up():
    commands_queue.append("up")


def move_down():
    commands_queue.append("down")


def move_left():
    commands_queue.append("left")


def move_right():
    commands_queue.append("right")


is_processing = False


def process_game():
    global is_processing
    global STEP_LENGTH

    coords_now = canvas.coords(robot)
    print(coords_now)
    print(robot)

    if len(commands_queue) == 0:
        finish_check(coords_now, finish_coords)

    if len(commands_queue) > 0:
        command = commands_queue.pop(0)

        if command == "up":
            future_coords = [
                coords_now[0],
                coords_now[1] - STEP_LENGTH,
                coords_now[2],
                coords_now[3] - STEP_LENGTH,
            ]

            next_coords = coords_now[1] - STEP_LENGTH
            print(next_coords)

            if next_coords >= 0:
                canvas.move(robot, 0, -STEP_LENGTH)
            else:
                label_change(f"Наступний крок неможливий: {next_coords} < {0}")
                reset_robot()
                return

        elif command == "down":
            future_coords = [
                coords_now[0],
                coords_now[1] + STEP_LENGTH,
                coords_now[2],
                coords_now[3] + STEP_LENGTH,
            ]

            next_coords = coords_now[3] + STEP_LENGTH
            print(next_coords)

            if next_coords <= FIELD_HEIGHT:
                canvas.move(robot, 0, STEP_LENGTH)
            else:
                label_change(f"Наступний крок неможливий: {next_coords} > {FIELD_HEIGHT}")
                reset_robot()
                return

        elif command == "left":
            future_coords = [
                coords_now[0] - STEP_LENGTH,
                coords_now[1],
                coords_now[2] - STEP_LENGTH,
                coords_now[3],
            ]

            next_coords = coords_now[0] - STEP_LENGTH
            print(next_coords)

            if next_coords >= 0:
                canvas.move(robot, -STEP_LENGTH, 0)
            else:
                label_change(f"Наступний крок неможливий: {next_coords} < {0}")
                reset_robot()
                return

        elif command == "right":
            future_coords = [
                coords_now[0] + STEP_LENGTH,
                coords_now[1],
                coords_now[2] + STEP_LENGTH,
                coords_now[3],
            ]

            next_coords = coords_now[2] + STEP_LENGTH
            print(next_coords)

            if next_coords <= FIELD_WIDTH:
                canvas.move(robot, STEP_LENGTH, 0)
            else:
                label_change(f"Наступний крок неможливий: {next_coords} > {FIELD_WIDTH}")
                reset_robot()
                return

        if future_coords in walls:
            label_change("Ти потрапив у лаву. Упс...")
            reset_robot()
            return

        canvas.after(500, process_game)


def finish_check(r_сoords, f_coords):
    global is_processing
    global CURRENT_LEVEL

    if r_сoords == f_coords:
        is_processing = False

        if CURRENT_LEVEL + 1 == len(levels):
            canvas.delete("all")
            label_change("Ти пройшов всі рівні. Нові рівні в розработці", new_color="purple")
            return

        else:
            label_change("Рівень пройдено!", new_color="green")
            origin_label(2000)
            commands_queue.clear()
            CURRENT_LEVEL += 1
            level_playing_now.configure(text=f"Рівень №{CURRENT_LEVEL + 1}")

            # Оновлення підказок рівня
            hint_text = LEVEL_HINTS[CURRENT_LEVEL].replace("{USER_NAME}", USER_NAME)
            level_doc_label.configure(text=hint_text)

            canvas.delete("all")
            global robot, robot_coords, finish_coords, walls
            robot, robot_coords, finish_coords, walls = render_map()
            return

    else:
        label_change("Команди вичерпано!")
        reset_robot()
        commands_queue.clear()
        return


def reset_robot():
    if robot_coords:
        commands_queue.clear()
        label_change("Відновлення...", RESPAWN_TIME)
        origin_label(2000)

        def do_respawn():
            global is_processing
            canvas.coords(robot, robot_coords)
            is_processing = False

        canvas.after(RESPAWN_TIME, do_respawn)


def label_change(new_text, time=None, new_color=None):
    if time:
        canvas.after(time, label_change, new_text)
    elif new_color:
        warn_label.configure(text=new_text, fg=new_color)
    else:
        warn_label.configure(text=new_text, fg=new_color)


def origin_label(time):
    warn_label.after(time, lambda: label_change(new_text="", new_color="red"))


def button_click():
    global is_processing

    if is_processing:
        label_change("В процессі!")
        origin_label(2000)
        return

    is_processing = True

    code = input_field.get("1.0", "end-1c")

    try:
        exec(code)
        process_game()
    except Exception as exc:
        label_change(exc)
        origin_label(2000)
        is_processing = False


USER_NAME = ""


def start_game():
    global CURRENT_LEVEL, USER_NAME, robot, robot_coords, finish_coords, walls

    # Забираємо ім'я користувача
    USER_NAME = name_entry.get().strip()
    if not USER_NAME:
        USER_NAME = "Гравець"  # Якщо залишив порожнім

    # Отримуємо номер обраного рівня з випадаючого списку
    selected_level_str = level_var.get()
    CURRENT_LEVEL = int(selected_level_str.split()[-1]) - 1
    level_playing_now.configure(text=f"Рівень №{CURRENT_LEVEL + 1}")

    # Підказка для поточного рівня та заголовок для користувача
    level_doc_frame.configure(text=f" Завдання для {USER_NAME} ")
    hint_text = LEVEL_HINTS[CURRENT_LEVEL].replace("{USER_NAME}", USER_NAME)
    level_doc_label.configure(text=hint_text)

    # Ховаємо головне меню
    main_menu_frame.pack_forget()

    # Показуємо ігровий екран
    game_frame.pack(fill="both", expand=True)

    # Очищаємо полотно та перемальовуємо мапу під обраний рівень
    canvas.delete("all")
    robot, robot_coords, finish_coords, walls = render_map()


COMMANDS_LIST = ["move_up()", "move_down()", "move_left()", "move_right()"]


def check_intellisense(event):

    if event.keysym in ["Tab", "space", "Return", "Up", "Down", "Left", "Right"]:
        return

    current_line = input_field.get("insert linestart", "insert")

    words = current_line.split()
    current_word = words[-1] if words else ""

    intellisense_box.delete(0, tk.END)

    for command in COMMANDS_LIST:
        if current_word in command:
            # print(f"Автодополнение: {command}")
            intellisense_box.insert(tk.END, command)

    if intellisense_box.size() > 0 and current_word != "":
        cursor_pos = input_field.bbox("insert")
        intellisense_box.place(x=cursor_pos[0], y=cursor_pos[1] + cursor_pos[3])
    else:
        intellisense_box.place_forget()

    # print(f"Зараз ти пишеш: '{current_word}'")


input_field.bind("<KeyRelease>", check_intellisense)


def insert_intellisense(event):

    if intellisense_box.winfo_ismapped():
        suggested_word = intellisense_box.get(0)

        current_line = input_field.get("insert linestart", "insert")

        words = current_line.split()
        current_word = words[-1] if words else ""

        input_field.delete(f"insert - {len(current_word)} chars", "insert")
        input_field.insert("insert", suggested_word)

        intellisense_box.place_forget()

        return "break"
    else:
        return


input_field.bind("<Tab>", insert_intellisense)


def delete_word_shortcut(event):
    current_line = input_field.get("insert linestart", "insert")

    words = current_line.split()
    current_word = words[-1] if words else ""

    input_field.delete(f"insert - {len(current_word)} chars", "insert")


input_field.bind("<Control-BackSpace>", delete_word_shortcut)


def input_command(cmd):
    input_field.insert("insert", cmd + "\n")


execute_button = tk.Button(left_frame, text="Виконати код", font=("Fira Code", 14), command=button_click)
execute_button.pack(pady=5)

home_icon = tk.PhotoImage(file="icons/toHome.png").subsample(10)


def back_to_menu():
    game_frame.pack_forget()
    main_menu_frame.pack(pady=100)


back_to_menu_button = tk.Button(
    navigation_frame,
    image=home_icon,
    command=back_to_menu,
    bd=2,
    cursor="hand2",
)

back_to_menu_button.image = home_icon
back_to_menu_button.pack(padx=10, pady=10)

buttons_frame = tk.Frame(doc_frame)
buttons_frame.pack(pady=5)

# ГОЛОВНЕ МЕНЮ
main_menu_frame = tk.Frame(window)
main_menu_frame.pack(pady=100)

# Заголовок програми
title_label = tk.Label(main_menu_frame, text="— Algo-Trainer —", font=("Fira Code", 28, "bold"), fg="#2c3e50")
title_label.pack(pady=20)

# Поле введення імені
name_label = tk.Label(main_menu_frame, text="Введіть ваше ім'я:", font=("Fira Code", 14))
name_label.pack(pady=5)

name_entry = tk.Entry(main_menu_frame, font=("Fira Code", 14), width=20, justify="center")
name_entry.pack(pady=5)
name_entry.insert(0, "Користувач") # По дефолту, якщо нічого не введено

# Вибір рівня
level_label = tk.Label(main_menu_frame, text="Оберіть рівень для старту:", font=("Fira Code", 14))
level_label.pack(pady=10)

level_var = tk.StringVar(window)
level_var.set("Рівень 1")  # Що вибрано спочатку

# Автоматично створюємо список доступних рівнів на основі файлу json
level_options = [f"Рівень {i + 1}" for i in range(len(levels))]
level_dropdown = tk.OptionMenu(main_menu_frame, level_var, *level_options)
level_dropdown.config(font=("Fira Code", 12), width=12)
level_dropdown.pack(pady=5)

# Кнопка СТАРТ
start_button = tk.Button(
    main_menu_frame,
    text="СТАРТ ГРИ",
    font=("Fira Code", 14, "bold"),
    bg="#2ecc71",
    fg="white",
    padx=20,
    pady=10,
    command=start_game,
)
start_button.pack(pady=30)

window.mainloop()

# НА ЧЕМ ЗАКОНЧИЛ: кнопка выхода в меню, фрейм навигации
# СЛЕДУЮЩИЙ ШАГ: рефакторинг по файлам