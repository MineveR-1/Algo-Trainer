import tkinter as tk


def button_onClick():
    user_name = inputField.get()

    if user_name == "":
        textLabel.config(text="Чуєш ти, гей лгбтешний! Ти ім'я вписати забув!")
    else:
        textLabel.config(text=f"Привіт чел, якого звать — {user_name}! Ти готовий смоктать?")


window = tk.Tk()
window.title("My app")
window.geometry("900x600")

textLabel = tk.Label(window, text="Дипломна робота", font=("Cascadia Code", 20), wraplength=400)
textLabel.pack(pady=50)

inputField = tk.Entry(window, font=("Fira Code", 16))
inputField.pack(pady=30)

buttonInstance = tk.Button(window, text="Зробити", font=("Fira Code", 16), command=button_onClick)
buttonInstance.pack(pady=5)

window.mainloop()
