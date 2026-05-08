import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import sys
import subprocess
import re

class MegaIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("Ultra Python, BF & C IDE")
        self.root.geometry("1100x900")

        # Состояние приложения
        self.current_lang = "RU"
        self.current_theme = "dark"
        
        # Расширения
        self.extensions = {
            "Python": {"active": True, "desc": "Стандартный Python 3"},
            "BrainFuck": {"active": True, "desc": "Интерпретатор 8 команд"},
            "C": {"active": True, "desc": "Компиляция через GCC"}
        }

        self.translations = {
            "RU": {"run": "▶ Запуск", "debug": "🐞 Отладка", "save": "💾 Сохранить", "ext": "🧩 Расширения", "theme": "☀ Тема", "lang": "🌐 Язык"},
            "EN": {"run": "▶ Run", "debug": "🐞 Debug", "save": "💾 Save", "ext": "🧩 Extensions", "theme": "☀ Theme", "lang": "🌐 Language"},
            "AR": {"run": "تشغيل ▶", "debug": "تصحيح 🐞", "save": "حفظ 💾", "ext": "إضافат 🧩", "theme": "مظهر ☀", "lang": "لغة 🌐"}
        }

        self.themes = {
            "dark": {"bg": "#282c34", "fg": "#abb2bf", "line_bg": "#21252b", "toolbar": "#21252b", "output": "#1e2127", "insert": "white"},
            "light": {"bg": "#ffffff", "fg": "#2c3e50", "line_bg": "#f0f0f0", "toolbar": "#e1e1e1", "output": "#f9f9f9", "insert": "black"},
            "purple": {"bg": "#2e003e", "fg": "#e1bee7", "line_bg": "#1a0026", "toolbar": "#1a0026", "output": "#12001a", "insert": "#ea80fc"},
            "red": {"bg": "#2b0000", "fg": "#ffcccc", "line_bg": "#1a0000", "toolbar": "#1a0000", "output": "#150000", "insert": "#ff0000"}
        }

        self.setup_ui()

    def setup_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        t = self.themes[self.current_theme]
        txt = self.translations[self.current_lang]

        # --- TOOLBAR ---
        self.toolbar = tk.Frame(self.root, bg=t["toolbar"], height=45)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        self.add_btn(txt["run"], "#2ecc71", self.smart_run)
        self.add_btn(txt["debug"], "#e67e22", self.debug_code)
        self.add_btn(txt["save"], "#3498db", self.save_to_desktop)
        self.add_btn(txt["ext"], "#9b59b6", self.open_extensions_mgr)

        # Переключение тем (теперь по кругу: dark -> light -> purple -> red)
        self.add_btn(txt["theme"], "#34495e", self.cycle_theme, side=tk.RIGHT)
        
        self.lang_btn = tk.Menubutton(self.toolbar, text=txt["lang"], bg=t["toolbar"], fg=t["fg"], 
                                      relief=tk.FLAT, font=("Segoe UI", 9, "bold"))
        self.lang_menu = tk.Menu(self.lang_btn, tearoff=0)
        for l_name, l_code in [("Русский", "RU"), ("English", "EN"), ("العربية", "AR")]:
            self.lang_menu.add_command(label=l_name, command=lambda c=l_code: self.change_lang(c))
        self.lang_btn.config(menu=self.lang_menu)
        self.lang_btn.pack(side=tk.RIGHT, padx=10)

        # --- EDITOR & OUTPUT ---
        self.main_split = tk.PanedWindow(self.root, orient=tk.VERTICAL, bg=t["line_bg"], borderwidth=0)
        self.main_split.pack(expand=True, fill=tk.BOTH)

        self.editor = scrolledtext.ScrolledText(self.main_split, undo=True, bg=t["bg"], fg=t["fg"],
                                                insertbackground=t["insert"], font=("Consolas", 13), border=0)
        self.main_split.add(self.editor)
        
        self.output = tk.Text(self.main_split, height=10, bg=t["output"], fg="#61afef", font=("Consolas", 11), border=0)
        self.main_split.add(self.output)

        self.editor.bind("<KeyRelease>", self.highlight_syntax)

    def add_btn(self, text, color, cmd, side=tk.LEFT):
        tk.Button(self.toolbar, text=text, bg=color, fg="white", relief=tk.FLAT, 
                  command=cmd, font=("Segoe UI", 9, "bold"), padx=12, pady=5).pack(side=side, padx=5, pady=5)

    def change_lang(self, lang_code):
        self.current_lang = lang_code
        self.setup_ui()

    def cycle_theme(self):
        order = ["dark", "light", "purple", "red"]
        idx = (order.index(self.current_theme) + 1) % len(order)
        self.current_theme = order[idx]
        self.setup_ui()

    def open_extensions_mgr(self):
        win = tk.Toplevel(self.root)
        win.title("Plugin Manager")
        win.geometry("450x350")
        tk.Label(win, text="Управление модулями", font=("Arial", 12, "bold")).pack(pady=10)

        for name, data in list(self.extensions.items()):
            frame = tk.Frame(win, pady=10, padx=10)
            frame.pack(fill=tk.X)
            color = "#2ecc71" if data["active"] else "#e74c3c"
            status = "ACTIVE" if data["active"] else "OFF"
            tk.Label(frame, text=f"📦 {name}\n{data['desc']}", justify=tk.LEFT).pack(side=tk.LEFT)
            tk.Button(frame, text="Удалить", fg="red", command=lambda n=name: self.delete_ext(n, win)).pack(side=tk.RIGHT, padx=5)
            tk.Button(frame, text=status, bg=color, fg="white", width=8, 
                      command=lambda n=name: self.toggle_ext(n, win)).pack(side=tk.RIGHT)

    def toggle_ext(self, name, win):
        self.extensions[name]["active"] = not self.extensions[name]["active"]
        win.destroy()
        self.open_extensions_mgr()

    def delete_ext(self, name, win):
        if messagebox.askyesno("Confirm", f"Удалить расширение {name}?"):
            del self.extensions[name]
            win.destroy()
            self.open_extensions_mgr()

    def smart_run(self):
        code = self.editor.get("1.0", tk.END).strip()
        self.output.delete(1.0, tk.END)

        # Проверка на Brainfuck
        if self.extensions.get("BrainFuck") and self.extensions["BrainFuck"]["active"]:
            if all(c in "+-<>[]., \n\t" for c in code) and len(code) > 0:
                self.run_bf(code)
                return

        # Проверка на C
        if self.extensions.get("C") and self.extensions["C"]["active"]:
            if "#include" in code or "int main" in code:
                self.run_c(code)
                return

        # Python запуск
        if self.extensions.get("Python") and self.extensions["Python"]["active"]:
            with open("temp_exec.py", "w", encoding="utf-8") as f:
                f.write(code)
            p = subprocess.Popen([sys.executable, "temp_exec.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            out, err = p.communicate()
            self.output.insert(tk.END, out + err)

    def run_bf(self, code):
        self.output.insert(tk.END, "--- BF Output ---\n")
        tape, ptr, pc, out = [0]*30000, 0, 0, ""
        stack, loops = [], {}
        for i, c in enumerate(code):
            if c == '[': stack.append(i)
            elif c == ']': 
                if stack:
                    start = stack.pop()
                    loops[start], loops[i] = i, start
        
        while pc < len(code):
            c = code[pc]
            if c == '>': ptr += 1
            elif c == '<': ptr -= 1
            elif c == '+': tape[ptr] = (tape[ptr] + 1) % 256
            elif c == '-': tape[ptr] = (tape[ptr] - 1) % 256
            elif c == '.': out += chr(tape[ptr])
            elif c == '[' and tape[ptr] == 0: pc = loops.get(pc, pc)
            elif c == ']' and tape[ptr] != 0: pc = loops.get(pc, pc)
            pc += 1
        self.output.insert(tk.END, out + "\n")

    def run_c(self, code):
        self.output.insert(tk.END, "--- C Compilation ---\n")
        with open("temp_c.c", "w", encoding="utf-8") as f:
            f.write(code)
        
        # Компиляция
        comp = subprocess.Popen(["gcc", "temp_c.c", "-o", "temp_c.exe"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        cout, cerr = comp.communicate()
        
        if cerr:
            self.output.insert(tk.END, "Errors:\n" + cerr)
        else:
            # Запуск
            run = subprocess.Popen(["./temp_c.exe" if sys.platform != "win32" else "temp_c.exe"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            rout, rerr = run.communicate()
            self.output.insert(tk.END, rout + rerr)

    def debug_code(self):
        path = os.path.join(os.path.expanduser("~/Desktop"), "debug_temp.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.editor.get("1.0", tk.END))
        if sys.platform == "win32":
            os.system(f"start cmd /k {sys.executable} -m pdb {path}")
        else:
            messagebox.showinfo("Debug", "Debug mode started in terminal")

    def save_to_desktop(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        f = filedialog.asksaveasfilename(initialdir=desktop, defaultextension=".py")
        if f:
            with open(f, "w", encoding="utf-8") as file:
                file.write(self.editor.get("1.0", tk.END))
            messagebox.showinfo("Saved", "Файл на рабочем столе!")

    def highlight_syntax(self, event=None):
        content = self.editor.get("1.0", tk.END)
        self.editor.tag_remove("kw", "1.0", tk.END)
        self.editor.tag_configure("kw", foreground="#c678dd" if self.current_theme != "light" else "#a626a4")
        # Добавил ключевые слова C в регулярку
        keywords = r'\b(def|class|if|else|return|import|print|for|while|int|include|void|char|main|printf|scanf)\b'
        for m in re.finditer(keywords, content):
            self.editor.tag_add("kw", f"1.0 + {m.start()} chars", f"1.0 + {m.end()} chars")

if __name__ == "__main__":
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    app = MegaIDE(root)
    root.mainloop()