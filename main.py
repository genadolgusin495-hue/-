import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("950x650")
        self.root.minsize(700, 500)

        # 1. Предопределённые цитаты
        self.predefined_quotes = [
            {"text": "Жизнь — это то, что случается с тобой, пока ты строишь другие планы.", "author": "Джон Леннон", "topic": "Жизнь"},
            {"text": "Единственный способ делать великую работу — любить то, что вы делаете.", "author": "Стив Джобс", "topic": "Успех"},
            {"text": "Будьте собой — прочие роли уже заняты.", "author": "Оскар Уайльд", "topic": "Индивидуальность"},
            {"text": "Успех — это способность идти от неудачи к неудаче, не теряя энтузиазма.", "author": "Уинстон Черчилль", "topic": "Успех"},
            {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "topic": "Образование"}
        ]

        self.history = []
        self.history_file = "quotes_history.json"
        self._load_history()
        self._build_ui()
        self._update_history_display()

    def _build_ui(self):
        # 📦 Блок отображения текущей цитаты
        display_frame = ttk.LabelFrame(self.root, text="Текущая цитата", padding=10)
        display_frame.pack(fill="x", padx=10, pady=5)

        self.quote_label = ttk.Label(display_frame, text="Нажмите кнопку ниже, чтобы сгенерировать цитату",
                                     wraplength=850, justify="center", font=("Segoe UI", 12))
        self.quote_label.pack(pady=10)

        # 🎮 Кнопка генерации
        self.generate_btn = ttk.Button(self.root, text="🎲 Сгенерировать цитату", command=self._generate_quote)
        self.generate_btn.pack(pady=5)

        # ➕ Блок добавления новой цитаты
        add_frame = ttk.LabelFrame(self.root, text="Добавить новую цитату в базу", padding=10)
        add_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(add_frame, text="Текст:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.add_text_entry = ttk.Entry(add_frame, width=65)
        self.add_text_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)

        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.add_author_entry = ttk.Entry(add_frame, width=30)
        self.add_author_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2)

        ttk.Label(add_frame, text="Тема:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.add_topic_entry = ttk.Entry(add_frame, width=30)
        self.add_topic_entry.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        self.add_btn = ttk.Button(add_frame, text="➕ Добавить", command=self._add_new_quote)
        self.add_btn.grid(row=3, column=0, columnspan=2, pady=8)
        add_frame.columnconfigure(1, weight=1)

        # 🔍 Блок фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтры истории", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        self.author_var = tk.StringVar(value="Все авторы")
        self.topic_var = tk.StringVar(value="Все темы")

        ttk.Label(filter_frame, text="Автор:").pack(side="left", padx=5)
        self.author_cb = ttk.Combobox(filter_frame, textvariable=self.author_var, state="readonly", width=20)
        self.author_cb.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Тема:").pack(side="left", padx=5)
        self.topic_cb = ttk.Combobox(filter_frame, textvariable=self.topic_var, state="readonly", width=20)
        self.topic_cb.pack(side="left", padx=5)

        self.filter_btn = ttk.Button(filter_frame, text="🔍 Применить", command=self._update_history_display)
        self.filter_btn.pack(side="left", padx=10)
        self._update_filters()

        # 📜 Список истории
        history_frame = ttk.LabelFrame(self.root, text="История сгенерированных цитат", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.history_tree = ttk.Treeview(history_frame, columns=("text", "author", "topic"), show="headings", height=10)
        self.history_tree.heading("text", text="Текст цитаты")
        self.history_tree.heading("author", text="Автор")
        self.history_tree.heading("topic", text="Тема")
        self.history_tree.column("text", width=480)
        self.history_tree.column("author", width=150)
        self.history_tree.column("topic", width=100)

        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # 💾 Кнопки сохранения/загрузки
        io_frame = ttk.Frame(self.root)
        io_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(io_frame, text="💾 Сохранить историю в JSON", command=self._save_history).pack(side="left", padx=5)
        ttk.Button(io_frame, text="📂 Загрузить историю из JSON", command=self._load_history).pack(side="left", padx=5)

    def _generate_quote(self):
        all_quotes = self.predefined_quotes + self.history
        if not all_quotes:
            messagebox.showwarning("Внимание", "База цитат пуста.")
            return

        quote = random.choice(all_quotes)
        self.quote_label.config(text=f'«{quote["text"]}»\n— {quote["author"]} ({quote["topic"]})')

        # Добавляем в историю, если её там ещё нет
        if quote not in self.history:
            self.history.append(quote.copy())
            self._update_history_display()
            self._update_filters()

    def _add_new_quote(self):
        text = self.add_text_entry.get().strip()
        author = self.add_author_entry.get().strip()
        topic = self.add_topic_entry.get().strip()

        # 6. Проверка корректности ввода
        if not text or not author or not topic:
            messagebox.showerror("Ошибка ввода", "Все поля (Текст, Автор, Тема) должны быть заполнены!")
            return

        new_quote = {"text": text, "author": author, "topic": topic}
        self.predefined_quotes.append(new_quote)

        # Очистка полей
        self.add_text_entry.delete(0, tk.END)
        self.add_author_entry.delete(0, tk.END)
        self.add_topic_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", "Цитата добавлена в базу и доступна для генерации.")
        self._update_filters()

    def _update_filters(self):
        all_quotes = self.predefined_quotes + self.history
        authors = sorted(list(set(q["author"] for q in all_quotes)))
        topics = sorted(list(set(q["topic"] for q in all_quotes)))

        self.author_cb["values"] = ["Все авторы"] + authors
        self.topic_cb["values"] = ["Все темы"] + topics

    def _update_history_display(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        author_filter = self.author_var.get()
        topic_filter = self.topic_var.get()

        for q in self.history:
            match_author = (author_filter == "Все авторы") or (q["author"] == author_filter)
            match_topic = (topic_filter == "Все темы") or (q["topic"] == topic_filter)

            if match_author and match_topic:
                self.history_tree.insert("", tk.END, values=(q["text"], q["author"], q["topic"]))

    def _save_history(self):
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Сохранение", "История успешно сохранена!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить историю:\n{e}")

    def _load_history(self):
        if not os.path.exists(self.history_file):
            messagebox.showinfo("Информация", "Файл истории не найден. Загрузка не требуется.")
            return
        try:
            with open(self.history_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, list):
                    self.history = loaded
                    self._update_history_display()
                    self._update_filters()
                    messagebox.showinfo("Загрузка", "История успешно загружена!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить историю:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()
