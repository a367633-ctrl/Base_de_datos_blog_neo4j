from datetime import datetime
from tkinter import ttk, messagebox
import customtkinter as ctk

from config.database import Neo4jConnection
from repositories.schema_repo import SchemaRepository
from repositories.user_repo import UserRepository
from repositories.article_repo import ArticleRepository
from repositories.comment_repo import CommentRepository
from repositories.tag_repo import TagRepository
from repositories.category_repo import CategoryRepository


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class BlogNeo4jApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Administrador de Blog - Neo4j Graph DB")
        self.geometry("1200x740")
        self.minsize(1050, 650)

        self.db = Neo4jConnection()
        try:
            self.db.connect()
            SchemaRepository().init_constraints()
        except Exception as e:
            messagebox.showerror("Error de Conexión", f"No se pudo conectar a Neo4j:\n{e}")
            self.destroy()
            return

        self.user_repo = UserRepository()
        self.article_repo = ArticleRepository()
        self.comment_repo = CommentRepository()
        self.tag_repo = TagRepository()
        self.category_repo = CategoryRepository()

        self.selected_comment_id = None
        self.articles_cache = {}

        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self._style_tables()
        self._build_ui()
        self.show_view("users")

    def _style_tables(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#2b2b2b",
            foreground="white",
            fieldbackground="#2b2b2b",
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background="#1f538d",
            foreground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold")
        )
        style.map("Treeview", background=[("selected", "#144870")])

    def _build_ui(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(8, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="Neo4j Blog\nCRUD Manager",
            font=ctk.CTkFont(size=20, weight="bold")
        ).grid(row=0, column=0, padx=20, pady=(24, 18))

        menu_items = [
            ("1. Users (Usuarios)", "users"),
            ("2. Articles (Artículos)", "articles"),
            ("3. Comments (Comentarios)", "comments"),
            ("4. Tags (Etiquetas)", "tags"),
            ("5. Categories (Categorías)", "categories"),
            ("6. Relaciones N-a-N", "relations"),
        ]

        self.nav_buttons = {}
        for idx, (label, key) in enumerate(menu_items, start=1):
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                height=40,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                command=lambda k=key: self.show_view(k)
            )
            btn.grid(row=idx, column=0, padx=14, pady=5, sticky="ew")
            self.nav_buttons[key] = btn

        ctk.CTkButton(
            sidebar,
            text="Salir del Sistema",
            fg_color="#8b1e1e",
            hover_color="#a82828",
            command=self.on_closing
        ).grid(row=9, column=0, padx=14, pady=20, sticky="ew")

        self.main_area = ctk.CTkFrame(self, corner_radius=10)
        self.main_area.grid(row=0, column=1, padx=14, pady=14, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)

        self.views = {}
        self._build_users_view()
        self._build_articles_view()
        self._build_comments_view()
        self._build_tags_view()
        self._build_categories_view()
        self._build_relations_view()

    def show_view(self, key: str):
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color="#1f538d" if k == key else "transparent")
        self.views[key].tkraise()

        if key == "users":
            self.refresh_users()
        elif key == "articles":
            self.refresh_articles()
        elif key == "comments":
            self.refresh_comments()
        elif key == "tags":
            self.refresh_tags()
        elif key == "categories":
            self.refresh_categories()
        elif key == "relations":
            self.refresh_relations_combos()

    # 1. USERS
    def _build_users_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["users"] = v

        ctk.CTkLabel(v, text="1. Gestión de Users (name, email)", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        form = ctk.CTkFrame(v)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(form, text="Name:").grid(row=0, column=0, padx=8, pady=10)
        self.u_name = ctk.CTkEntry(form, placeholder_text="Ej. Ana López")
        self.u_name.grid(row=0, column=1, padx=8, pady=10, sticky="ew")

        ctk.CTkLabel(form, text="Email:").grid(row=0, column=2, padx=8, pady=10)
        self.u_email = ctk.CTkEntry(form, placeholder_text="Ej. ana@blog.com")
        self.u_email.grid(row=0, column=3, padx=8, pady=10, sticky="ew")

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=1, column=0, columnspan=4, pady=(0, 10))

        ctk.CTkButton(btns, text="Crear Usuario", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_create_user).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Buscar por Email", command=self.btn_search_user).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Actualizar Nombre", fg_color="#ed6c02", hover_color="#e65100",
                      command=self.btn_update_user).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Eliminar Usuario", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_delete_user).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Ver Todos / Refrescar", command=self.refresh_users).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Limpiar Campos", fg_color="gray40", hover_color="gray30",
                      command=self.clear_user_fields).pack(side="left", padx=5)

        self.users_table = ttk.Treeview(v, columns=("name", "email"), show="headings")
        self.users_table.heading("name", text="Name")
        self.users_table.heading("email", text="Email")
        self.users_table.grid(row=2, column=0, sticky="nsew")
        self.users_table.bind("<<TreeviewSelect>>", self.on_select_user)

    def refresh_users(self):
        self.users_table.delete(*self.users_table.get_children())
        for u in self.user_repo.get_all():
            self.users_table.insert("", "end", values=(u["name"], u["email"]))

    def on_select_user(self, _e):
        sel = self.users_table.selection()
        if sel:
            name, email = self.users_table.item(sel[0], "values")
            self.u_name.delete(0, "end")
            self.u_name.insert(0, name)
            self.u_email.delete(0, "end")
            self.u_email.insert(0, email)

    def clear_user_fields(self):
        self.u_name.delete(0, "end")
        self.u_email.delete(0, "end")

    def btn_create_user(self):
        if not self.u_name.get().strip() or not self.u_email.get().strip():
            messagebox.showwarning("Aviso", "Completa Name y Email.")
            return
        try:
            self.user_repo.create(self.u_name.get(), self.u_email.get())
            messagebox.showinfo("Éxito", "Usuario creado.")
            self.clear_user_fields()
            self.refresh_users()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def btn_search_user(self):
        self.users_table.delete(*self.users_table.get_children())
        for u in self.user_repo.search_by_email(self.u_email.get()):
            self.users_table.insert("", "end", values=(u["name"], u["email"]))

    def btn_update_user(self):
        if not self.u_email.get().strip() or not self.u_name.get().strip():
            messagebox.showwarning("Aviso", "Indica Email y el nuevo Name.")
            return
        res = self.user_repo.update(self.u_email.get(), self.u_name.get())
        if res:
            messagebox.showinfo("Éxito", "Usuario actualizado.")
            self.refresh_users()
        else:
            messagebox.showerror("Error", "No se encontró el usuario con ese email.")

    def btn_delete_user(self):
        email = self.u_email.get().strip()
        if not email:
            messagebox.showwarning("Aviso", "Selecciona o escribe un Email.")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar usuario {email}?"):
            self.user_repo.delete(email)
            self.clear_user_fields()
            self.refresh_users()

    # 2. ARTICLES
    def _build_articles_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["articles"] = v

        ctk.CTkLabel(v, text="2. Gestión de Articles (title, date, text) y Autor (1-to-N)",
                     font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 10))

        form = ctk.CTkFrame(v)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((1, 3, 5), weight=1)

        ctk.CTkLabel(form, text="Autor (User):").grid(row=0, column=0, padx=6, pady=8)
        self.a_author = ctk.CTkComboBox(form, values=[])
        self.a_author.grid(row=0, column=1, padx=6, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Title:").grid(row=0, column=2, padx=6, pady=8)
        self.a_title = ctk.CTkEntry(form, placeholder_text="Título del artículo")
        self.a_title.grid(row=0, column=3, padx=6, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Date:").grid(row=0, column=4, padx=6, pady=8)
        self.a_date = ctk.CTkEntry(form, placeholder_text="YYYY-MM-DD")
        self.a_date.grid(row=0, column=5, padx=6, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Text:").grid(row=1, column=0, padx=6, pady=6, sticky="nw")
        self.a_text = ctk.CTkTextbox(form, height=65)
        self.a_text.grid(row=1, column=1, columnspan=5, padx=6, pady=6, sticky="ew")

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=2, column=0, columnspan=6, pady=(4, 10))

        ctk.CTkButton(btns, text="Crear Artículo", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_create_article).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Buscar por Título", command=self.btn_search_article).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Actualizar Artículo", fg_color="#ed6c02", hover_color="#e65100",
                      command=self.btn_update_article).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Eliminar Artículo", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_delete_article).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Ver Todos / Refrescar", command=self.refresh_articles).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Limpiar Campos", fg_color="gray40", hover_color="gray30",
                      command=self.clear_article_fields).pack(side="left", padx=5)

        cols = ("title", "date", "author", "tags", "categories")
        self.articles_table = ttk.Treeview(v, columns=cols, show="headings")
        self.articles_table.heading("title", text="Title")
        self.articles_table.heading("date", text="Date")
        self.articles_table.heading("author", text="Autor (User)")
        self.articles_table.heading("tags", text="Tags Vinculados")
        self.articles_table.heading("categories", text="Categories Vinculadas")
        self.articles_table.grid(row=2, column=0, sticky="nsew")
        self.articles_table.bind("<<TreeviewSelect>>", self.on_select_article)

    def refresh_articles(self):
        users = [u["email"] for u in self.user_repo.get_all()]
        self.a_author.configure(values=users if users else ["Sin usuarios"])
        if users:
            self.a_author.set(users[0])
        if not self.a_date.get().strip():
            self.a_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        self.articles_table.delete(*self.articles_table.get_children())
        self.articles_cache.clear()
        for a in self.article_repo.get_all():
            self.articles_cache[a["title"]] = a
            self.articles_table.insert("", "end", values=(
                a["title"], a["date"], a["author_email"],
                ", ".join(a["tags"]), ", ".join(a["categories"])
            ))

    def on_select_article(self, _e):
        sel = self.articles_table.selection()
        if sel:
            title = self.articles_table.item(sel[0], "values")[0]
            art = self.articles_cache.get(title)
            if art:
                self.a_author.set(art["author_email"])
                self.a_title.delete(0, "end")
                self.a_title.insert(0, art["title"])
                self.a_date.delete(0, "end")
                self.a_date.insert(0, art["date"])
                self.a_text.delete("1.0", "end")
                self.a_text.insert("1.0", art["text"])

    def clear_article_fields(self):
        self.a_title.delete(0, "end")
        self.a_date.delete(0, "end")
        self.a_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.a_text.delete("1.0", "end")

    def btn_create_article(self):
        author = self.a_author.get().strip()
        title = self.a_title.get().strip()
        date = self.a_date.get().strip()
        text = self.a_text.get("1.0", "end").strip()
        if not author or author == "Sin usuarios" or not title or not text:
            messagebox.showwarning("Aviso", "Verifica autor, título y texto.")
            return
        try:
            self.article_repo.create(author, title, date, text)
            messagebox.showinfo("Éxito", "Artículo creado y vinculado al usuario.")
            self.clear_article_fields()
            self.refresh_articles()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def btn_search_article(self):
        self.articles_table.delete(*self.articles_table.get_children())
        for a in self.article_repo.search_by_title(self.a_title.get()):
            self.articles_cache[a["title"]] = a
            self.articles_table.insert("", "end", values=(
                a["title"], a["date"], a["author_email"],
                ", ".join(a["tags"]), ", ".join(a["categories"])
            ))

    def btn_update_article(self):
        title = self.a_title.get().strip()
        date = self.a_date.get().strip()
        text = self.a_text.get("1.0", "end").strip()
        if not title or not text:
            messagebox.showwarning("Aviso", "Selecciona un artículo e indica fecha y texto.")
            return
        if self.article_repo.update(title, date, text):
            messagebox.showinfo("Éxito", "Artículo actualizado.")
            self.refresh_articles()
        else:
            messagebox.showerror("Error", "No se encontró el artículo.")

    def btn_delete_article(self):
        title = self.a_title.get().strip()
        if not title:
            messagebox.showwarning("Aviso", "Selecciona o escribe un título.")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar artículo '{title}' y sus comentarios?"):
            self.article_repo.delete(title)
            self.clear_article_fields()
            self.refresh_articles()

    # 3. COMMENTS
    def _build_comments_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["comments"] = v

        ctk.CTkLabel(v, text="3. Gestión de Comments (name, url) y Relaciones (User / Article)",
                     font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 10))

        form = ctk.CTkFrame(v)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(form, text="User (Autor):").grid(row=0, column=0, padx=8, pady=8)
        self.c_user = ctk.CTkComboBox(form, values=[])
        self.c_user.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Article:").grid(row=0, column=2, padx=8, pady=8)
        self.c_article = ctk.CTkComboBox(form, values=[])
        self.c_article.grid(row=0, column=3, padx=8, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="Name:").grid(row=1, column=0, padx=8, pady=8)
        self.c_name = ctk.CTkEntry(form, placeholder_text="Texto / Nombre del comentario")
        self.c_name.grid(row=1, column=1, padx=8, pady=8, sticky="ew")

        ctk.CTkLabel(form, text="URL:").grid(row=1, column=2, padx=8, pady=8)
        self.c_url = ctk.CTkEntry(form, placeholder_text="/comments/mi-comentario")
        self.c_url.grid(row=1, column=3, padx=8, pady=8, sticky="ew")

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=2, column=0, columnspan=4, pady=(4, 10))

        ctk.CTkButton(btns, text="Crear Comentario", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_create_comment).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Buscar por Artículo", command=self.btn_search_comment).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Actualizar Comentario", fg_color="#ed6c02", hover_color="#e65100",
                      command=self.btn_update_comment).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Eliminar Comentario", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_delete_comment).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Ver Todos / Refrescar", command=self.refresh_comments).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Limpiar Campos", fg_color="gray40", hover_color="gray30",
                      command=self.clear_comment_fields).pack(side="left", padx=5)

        cols = ("id", "name", "url", "user", "article")
        self.comments_table = ttk.Treeview(v, columns=cols, show="headings")
        self.comments_table.heading("id", text="ID")
        self.comments_table.heading("name", text="Name")
        self.comments_table.heading("url", text="URL")
        self.comments_table.heading("user", text="User (1-to-N)")
        self.comments_table.heading("article", text="Article (1-to-N)")
        self.comments_table.column("id", width=80)
        self.comments_table.grid(row=2, column=0, sticky="nsew")
        self.comments_table.bind("<<TreeviewSelect>>", self.on_select_comment)

    def refresh_comments(self):
        users = [u["email"] for u in self.user_repo.get_all()]
        arts = [a["title"] for a in self.article_repo.get_all()]
        self.c_user.configure(values=users if users else ["Sin usuarios"])
        self.c_article.configure(values=arts if arts else ["Sin artículos"])
        if users:
            self.c_user.set(users[0])
        if arts:
            self.c_article.set(arts[0])

        self.comments_table.delete(*self.comments_table.get_children())
        for c in self.comment_repo.get_all():
            self.comments_table.insert("", "end", values=(
                c["id"], c["name"], c["url"], c["user_email"], c["article_title"]
            ))

    def on_select_comment(self, _e):
        sel = self.comments_table.selection()
        if sel:
            cid, name, url, user, article = self.comments_table.item(sel[0], "values")
            self.selected_comment_id = cid
            self.c_user.set(user)
            self.c_article.set(article)
            self.c_name.delete(0, "end")
            self.c_name.insert(0, name)
            self.c_url.delete(0, "end")
            self.c_url.insert(0, url)

    def clear_comment_fields(self):
        self.selected_comment_id = None
        self.c_name.delete(0, "end")
        self.c_url.delete(0, "end")

    def btn_create_comment(self):
        user = self.c_user.get().strip()
        art = self.c_article.get().strip()
        name = self.c_name.get().strip()
        url = self.c_url.get().strip() or f"/comments/{name.lower().replace(' ', '-')}"
        if not name or user == "Sin usuarios" or art == "Sin artículos":
            messagebox.showwarning("Aviso", "Verifica usuario, artículo y nombre del comentario.")
            return
        self.comment_repo.create(user, art, name, url)
        messagebox.showinfo("Éxito", "Comentario creado y conectado a User y Article.")
        self.clear_comment_fields()
        self.refresh_comments()

    def btn_search_comment(self):
        self.comments_table.delete(*self.comments_table.get_children())
        for c in self.comment_repo.search_by_article(self.c_article.get()):
            self.comments_table.insert("", "end", values=(
                c["id"], c["name"], c["url"], c["user_email"], c["article_title"]
            ))

    def btn_update_comment(self):
        if not self.selected_comment_id:
            messagebox.showwarning("Aviso", "Selecciona primero un comentario de la tabla.")
            return
        self.comment_repo.update(self.selected_comment_id, self.c_name.get(), self.c_url.get())
        messagebox.showinfo("Éxito", "Comentario actualizado.")
        self.clear_comment_fields()
        self.refresh_comments()

    def btn_delete_comment(self):
        if not self.selected_comment_id:
            messagebox.showwarning("Aviso", "Selecciona un comentario de la tabla.")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar comentario seleccionado?"):
            self.comment_repo.delete(self.selected_comment_id)
            self.clear_comment_fields()
            self.refresh_comments()

    # 4. TAGS
    def _build_tags_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["tags"] = v

        ctk.CTkLabel(v, text="4. Gestión de Tags (name, url)", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        form = ctk.CTkFrame(v)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(form, text="Name:").grid(row=0, column=0, padx=8, pady=10)
        self.t_name = ctk.CTkEntry(form, placeholder_text="Ej. Neo4j")
        self.t_name.grid(row=0, column=1, padx=8, pady=10, sticky="ew")

        ctk.CTkLabel(form, text="URL:").grid(row=0, column=2, padx=8, pady=10)
        self.t_url = ctk.CTkEntry(form, placeholder_text="Ej. /tags/neo4j")
        self.t_url.grid(row=0, column=3, padx=8, pady=10, sticky="ew")

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=1, column=0, columnspan=4, pady=(0, 10))

        ctk.CTkButton(btns, text="Crear Tag", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_create_tag).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Buscar Tag", command=self.btn_search_tag).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Actualizar URL", fg_color="#ed6c02", hover_color="#e65100",
                      command=self.btn_update_tag).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Eliminar Tag", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_delete_tag).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Ver Todos / Refrescar", command=self.refresh_tags).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Limpiar Campos", fg_color="gray40", hover_color="gray30",
                      command=self.clear_tag_fields).pack(side="left", padx=5)

        self.tags_table = ttk.Treeview(v, columns=("name", "url"), show="headings")
        self.tags_table.heading("name", text="Name")
        self.tags_table.heading("url", text="URL")
        self.tags_table.grid(row=2, column=0, sticky="nsew")
        self.tags_table.bind("<<TreeviewSelect>>", self.on_select_tag)

    def refresh_tags(self):
        self.tags_table.delete(*self.tags_table.get_children())
        for t in self.tag_repo.get_all():
            self.tags_table.insert("", "end", values=(t["name"], t["url"]))

    def on_select_tag(self, _e):
        sel = self.tags_table.selection()
        if sel:
            name, url = self.tags_table.item(sel[0], "values")
            self.t_name.delete(0, "end")
            self.t_name.insert(0, name)
            self.t_url.delete(0, "end")
            self.t_url.insert(0, url)

    def clear_tag_fields(self):
        self.t_name.delete(0, "end")
        self.t_url.delete(0, "end")

    def btn_create_tag(self):
        name = self.t_name.get().strip()
        url = self.t_url.get().strip() or f"/tags/{name.lower().replace(' ', '-')}"
        if not name:
            messagebox.showwarning("Aviso", "Escribe el nombre del Tag.")
            return
        try:
            self.tag_repo.create(name, url)
            messagebox.showinfo("Éxito", "Tag creado.")
            self.clear_tag_fields()
            self.refresh_tags()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def btn_search_tag(self):
        self.tags_table.delete(*self.tags_table.get_children())
        for t in self.tag_repo.search_by_name(self.t_name.get()):
            self.tags_table.insert("", "end", values=(t["name"], t["url"]))

    def btn_update_tag(self):
        if self.tag_repo.update(self.t_name.get(), self.t_url.get()):
            messagebox.showinfo("Éxito", "URL del Tag actualizada.")
            self.refresh_tags()
        else:
            messagebox.showerror("Error", "No se encontró el Tag.")

    def btn_delete_tag(self):
        name = self.t_name.get().strip()
        if name and messagebox.askyesno("Confirmar", f"¿Eliminar Tag '{name}'?"):
            self.tag_repo.delete(name)
            self.clear_tag_fields()
            self.refresh_tags()

    # 5. CATEGORIES
    def _build_categories_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["categories"] = v

        ctk.CTkLabel(v, text="5. Gestión de Categories (name, url)", font=ctk.CTkFont(size=20, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )

        form = ctk.CTkFrame(v)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(form, text="Name:").grid(row=0, column=0, padx=8, pady=10)
        self.cat_name = ctk.CTkEntry(form, placeholder_text="Ej. Bases de Datos")
        self.cat_name.grid(row=0, column=1, padx=8, pady=10, sticky="ew")

        ctk.CTkLabel(form, text="URL:").grid(row=0, column=2, padx=8, pady=10)
        self.cat_url = ctk.CTkEntry(form, placeholder_text="Ej. /categories/bases-de-datos")
        self.cat_url.grid(row=0, column=3, padx=8, pady=10, sticky="ew")

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=1, column=0, columnspan=4, pady=(0, 10))

        ctk.CTkButton(btns, text="Crear Categoría", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_create_category).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Buscar Categoría", command=self.btn_search_category).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Actualizar URL", fg_color="#ed6c02", hover_color="#e65100",
                      command=self.btn_update_category).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Eliminar Categoría", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_delete_category).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Ver Todas / Refrescar", command=self.refresh_categories).pack(side="left", padx=5)
        ctk.CTkButton(btns, text="Limpiar Campos", fg_color="gray40", hover_color="gray30",
                      command=self.clear_category_fields).pack(side="left", padx=5)

        self.cats_table = ttk.Treeview(v, columns=("name", "url"), show="headings")
        self.cats_table.heading("name", text="Name")
        self.cats_table.heading("url", text="URL")
        self.cats_table.grid(row=2, column=0, sticky="nsew")
        self.cats_table.bind("<<TreeviewSelect>>", self.on_select_category)

    def refresh_categories(self):
        self.cats_table.delete(*self.cats_table.get_children())
        for c in self.category_repo.get_all():
            self.cats_table.insert("", "end", values=(c["name"], c["url"]))

    def on_select_category(self, _e):
        sel = self.cats_table.selection()
        if sel:
            name, url = self.cats_table.item(sel[0], "values")
            self.cat_name.delete(0, "end")
            self.cat_name.insert(0, name)
            self.cat_url.delete(0, "end")
            self.cat_url.insert(0, url)

    def clear_category_fields(self):
        self.cat_name.delete(0, "end")
        self.cat_url.delete(0, "end")

    def btn_create_category(self):
        name = self.cat_name.get().strip()
        url = self.cat_url.get().strip() or f"/categories/{name.lower().replace(' ', '-')}"
        if not name:
            messagebox.showwarning("Aviso", "Escribe el nombre de la Categoría.")
            return
        try:
            self.category_repo.create(name, url)
            messagebox.showinfo("Éxito", "Categoría creada.")
            self.clear_category_fields()
            self.refresh_categories()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def btn_search_category(self):
        self.cats_table.delete(*self.cats_table.get_children())
        for c in self.category_repo.search_by_name(self.cat_name.get()):
            self.cats_table.insert("", "end", values=(c["name"], c["url"]))

    def btn_update_category(self):
        if self.category_repo.update(self.cat_name.get(), self.cat_url.get()):
            messagebox.showinfo("Éxito", "URL de la Categoría actualizada.")
            self.refresh_categories()
        else:
            messagebox.showerror("Error", "No se encontró la Categoría.")

    def btn_delete_category(self):
        name = self.cat_name.get().strip()
        if name and messagebox.askyesno("Confirmar", f"¿Eliminar Categoría '{name}'?"):
            self.category_repo.delete(name)
            self.clear_category_fields()
            self.refresh_categories()

    # 6. RELACIONES N-TO-N
    def _build_relations_view(self):
        v = ctk.CTkFrame(self.main_area, fg_color="transparent")
        v.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        v.grid_columnconfigure(0, weight=1)
        v.grid_rowconfigure(2, weight=1)
        self.views["relations"] = v

        ctk.CTkLabel(v, text="6. Administración de Relaciones N-to-N (Tags y Categories)",
                     font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=0, sticky="w", pady=(0, 10))

        panel = ctk.CTkFrame(v)
        panel.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        panel.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(panel, text="Artículo:").grid(row=0, column=0, padx=8, pady=10)
        self.rel_article = ctk.CTkComboBox(panel, values=[])
        self.rel_article.grid(row=0, column=1, padx=8, pady=10, sticky="ew")

        ctk.CTkLabel(panel, text="Tag:").grid(row=0, column=2, padx=8, pady=10)
        self.rel_tag = ctk.CTkComboBox(panel, values=[])
        self.rel_tag.grid(row=0, column=3, padx=8, pady=10, sticky="ew")

        tag_btns = ctk.CTkFrame(panel, fg_color="transparent")
        tag_btns.grid(row=1, column=0, columnspan=4, pady=(0, 10))
        ctk.CTkButton(tag_btns, text="Asignar Tag a Artículo", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_link_tag).pack(side="left", padx=6)
        ctk.CTkButton(tag_btns, text="Quitar Tag de Artículo", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_unlink_tag).pack(side="left", padx=6)
        ctk.CTkButton(tag_btns, text="Filtrar Artículos por Tag",
                      command=self.btn_filter_by_tag).pack(side="left", padx=6)

        ctk.CTkLabel(panel, text="Categoría:").grid(row=2, column=2, padx=8, pady=10)
        self.rel_cat = ctk.CTkComboBox(panel, values=[])
        self.rel_cat.grid(row=2, column=3, padx=8, pady=10, sticky="ew")

        cat_btns = ctk.CTkFrame(panel, fg_color="transparent")
        cat_btns.grid(row=3, column=0, columnspan=4, pady=(0, 12))
        ctk.CTkButton(cat_btns, text="Asignar Categoría a Artículo", fg_color="#2e7d32", hover_color="#1b5e20",
                      command=self.btn_link_cat).pack(side="left", padx=6)
        ctk.CTkButton(cat_btns, text="Quitar Categoría de Artículo", fg_color="#c62828", hover_color="#8e0000",
                      command=self.btn_unlink_cat).pack(side="left", padx=6)
        ctk.CTkButton(cat_btns, text="Filtrar Artículos por Categoría",
                      command=self.btn_filter_by_cat).pack(side="left", padx=6)
        ctk.CTkButton(cat_btns, text="Ver Grafo Completo",
                      command=self.refresh_relations_combos).pack(side="left", padx=6)

        cols = ("title", "author", "date", "tags", "categories")
        self.rel_table = ttk.Treeview(v, columns=cols, show="headings")
        self.rel_table.heading("title", text="Article")
        self.rel_table.heading("author", text="Autor")
        self.rel_table.heading("date", text="Date")
        self.rel_table.heading("tags", text="Tags (N-to-N)")
        self.rel_table.heading("categories", text="Categories (N-to-N)")
        self.rel_table.grid(row=2, column=0, sticky="nsew")

    def refresh_relations_combos(self):
        arts = [a["title"] for a in self.article_repo.get_all()]
        tags = [t["name"] for t in self.tag_repo.get_all()]
        cats = [c["name"] for c in self.category_repo.get_all()]

        self.rel_article.configure(values=arts if arts else ["Sin artículos"])
        self.rel_tag.configure(values=tags if tags else ["Sin tags"])
        self.rel_cat.configure(values=cats if cats else ["Sin categorías"])

        if arts:
            self.rel_article.set(arts[0])
        if tags:
            self.rel_tag.set(tags[0])
        if cats:
            self.rel_cat.set(cats[0])

        self.rel_table.delete(*self.rel_table.get_children())
        for a in self.article_repo.get_all():
            self.rel_table.insert("", "end", values=(
                a["title"], a["author_name"], a["date"],
                ", ".join(a["tags"]), ", ".join(a["categories"])
            ))

    def btn_link_tag(self):
        self.tag_repo.link_to_article(self.rel_article.get(), self.rel_tag.get())
        messagebox.showinfo("Vinculado", "Relación (:Article)-[:TAGGED_WITH]->(:Tag) creada.")
        self.refresh_relations_combos()

    def btn_unlink_tag(self):
        self.tag_repo.unlink_from_article(self.rel_article.get(), self.rel_tag.get())
        messagebox.showinfo("Desvinculado", "Relación con Tag eliminada.")
        self.refresh_relations_combos()

    def btn_filter_by_tag(self):
        self.rel_table.delete(*self.rel_table.get_children())
        tag = self.rel_tag.get()
        for r in self.tag_repo.get_articles_by_tag(tag):
            self.rel_table.insert("", "end", values=(r["title"], r["author"], r["date"], tag, "-"))

    def btn_link_cat(self):
        self.category_repo.link_to_article(self.rel_article.get(), self.rel_cat.get())
        messagebox.showinfo("Vinculado", "Relación (:Article)-[:IN_CATEGORY]->(:Category) creada.")
        self.refresh_relations_combos()

    def btn_unlink_cat(self):
        self.category_repo.unlink_from_article(self.rel_article.get(), self.rel_cat.get())
        messagebox.showinfo("Desvinculado", "Relación con Categoría eliminada.")
        self.refresh_relations_combos()

    def btn_filter_by_cat(self):
        self.rel_table.delete(*self.rel_table.get_children())
        cat = self.rel_cat.get()
        for r in self.category_repo.get_articles_by_category(cat):
            self.rel_table.insert("", "end", values=(r["title"], r["author"], r["date"], "-", cat))

    def on_closing(self):
        self.db.close()
        self.destroy()


if __name__ == "__main__":
    app = BlogNeo4jApp()
    app.mainloop()
