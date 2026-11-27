import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

DB_NAME = "loja_manga.db"

class MangaStoreApp:
    def __init__(self, root):
        self.root = root
        root.title("Manga Store - Sistema de Loja")
        root.geometry("1100x720")
        root.minsize(900, 600)
        root.configure(bg="#f4f1fa")
        self.conn = sqlite3.connect(DB_NAME)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.create_tables()
        self.cart = []
        self.selected_product_id = None
        self.setup_style()
        self.build_ui()
        self.refresh_all()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, author TEXT, genre TEXT,
            price REAL NOT NULL DEFAULT 0, stock INTEGER NOT NULL DEFAULT 0,
            description TEXT DEFAULT ''
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT, phone TEXT
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER, date TEXT NOT NULL, total REAL NOT NULL,
            FOREIGN KEY(customer_id) REFERENCES customers(id)
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL, product_id INTEGER,
            title TEXT NOT NULL, quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY(order_id) REFERENCES orders(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )""")
        self.conn.commit()

    def setup_style(self):
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("TNotebook", background="#f4f1fa", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 9), font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=27, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("TButton", padding=6, font=("Segoe UI", 9))
        style.configure("Accent.TButton", background="#6c3fc5", foreground="white")
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#39235e")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#655879")

    def build_ui(self):
        header = tk.Frame(self.root, bg="#39235e", padx=18, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="📚 MANGA STORE", bg="#39235e", fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(header, text="Sistema de gerenciamento e vendas", bg="#39235e",
                 fg="#ded3f5", font=("Segoe UI", 10)).pack(side="right", pady=8)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=14, pady=14)

        self.dashboard = ttk.Frame(self.tabs, padding=14)
        self.products_tab = ttk.Frame(self.tabs, padding=14)
        self.customers_tab = ttk.Frame(self.tabs, padding=14)
        self.cart_tab = ttk.Frame(self.tabs, padding=14)
        self.orders_tab = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(self.dashboard, text="Início")
        self.tabs.add(self.products_tab, text="Produtos / Estoque")
        self.tabs.add(self.customers_tab, text="Clientes")
        self.tabs.add(self.cart_tab, text="Carrinho / Pedidos")
        self.tabs.add(self.orders_tab, text="Histórico")

        self.build_dashboard()
        self.build_products()
        self.build_customers()
        self.build_cart()
        self.build_orders()

    def build_dashboard(self):
        ttk.Label(self.dashboard, text="Painel geral", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.dashboard, text="Resumo da loja e acesso às principais funções.",
                  style="Sub.TLabel").pack(anchor="w", pady=(2, 16))
        self.stats_frame = tk.Frame(self.dashboard, bg="#f4f1fa")
        self.stats_frame.pack(fill="x")
        self.stat_labels = {}
        for key, label in [("products", "Produtos cadastrados"), ("stock", "Unidades em estoque"),
                            ("customers", "Clientes cadastrados"), ("orders", "Pedidos realizados")]:
            card = tk.Frame(self.stats_frame, bg="white", padx=18, pady=18,
                            highlightbackground="#e0d8ee", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(card, text=label, bg="white", fg="#655879",
                    font=("Segoe UI", 10)).pack(anchor="w")
            value = tk.Label(card, text="0", bg="white", fg="#6c3fc5",
                            font=("Segoe UI", 24, "bold"))
            value.pack(anchor="w", pady=(8, 0))
            self.stat_labels[key] = value
        ttk.Label(self.dashboard, text="Recursos do sistema", style="Title.TLabel").pack(anchor="w", pady=(24, 10))
        features = [
            "• Cadastro, edição e remoção de mangás",
            "• Pesquisa por título, autor ou gênero",
            "• Controle de estoque e atualização de quantidades",
            "• Cadastro de clientes",
            "• Carrinho com cálculo automático de total",
            "• Finalização de pedido e baixa automática no estoque",
            "• Histórico de pedidos armazenado no banco de dados"
        ]
        for f in features:
            ttk.Label(self.dashboard, text=f, font=("Segoe UI", 11)).pack(anchor="w", pady=3)

    def build_products(self):
        ttk.Label(self.products_tab, text="Produtos e controle de estoque", style="Title.TLabel").pack(anchor="w")
        search_row = ttk.Frame(self.products_tab)
        search_row.pack(fill="x", pady=10)
        ttk.Label(search_row, text="Pesquisar (título, autor ou gênero):").pack(side="left")
        self.product_search = tk.StringVar()
        search_entry = ttk.Entry(search_row, textvariable=self.product_search, width=36)
        search_entry.pack(side="left", padx=8)
        search_entry.bind("<KeyRelease>", lambda e: self.refresh_products())
        ttk.Button(search_row, text="Limpar busca", command=lambda: (self.product_search.set(""), self.refresh_products())).pack(side="left")

        columns = ("id", "title", "author", "genre", "price", "stock")
        self.products_tree = ttk.Treeview(self.products_tab, columns=columns, show="headings", height=12)
        headings = {"id":"ID", "title":"Título", "author":"Autor", "genre":"Gênero", "price":"Preço", "stock":"Estoque"}
        widths = {"id":45, "title":280, "author":160, "genre":140, "price":90, "stock":75}
        for col in columns:
            self.products_tree.heading(col, text=headings[col])
            self.products_tree.column(col, width=widths[col], anchor="center" if col in ("id","price","stock") else "w")
        self.products_tree.pack(fill="both", expand=True)
        self.products_tree.bind("<<TreeviewSelect>>", self.on_product_select)

        form = ttk.LabelFrame(self.products_tab, text="Dados do mangá", padding=10)
        form.pack(fill="x", pady=(10, 4))
        self.p_title = tk.StringVar(); self.p_author = tk.StringVar(); self.p_genre = tk.StringVar()
        self.p_price = tk.StringVar(); self.p_stock = tk.StringVar(); self.p_desc = tk.StringVar()
        fields = [("Título", self.p_title), ("Autor", self.p_author), ("Gênero", self.p_genre),
                  ("Preço (R$)", self.p_price), ("Estoque", self.p_stock)]
        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=i, sticky="w", padx=4)
            ttk.Entry(form, textvariable=var, width=19).grid(row=1, column=i, padx=4, pady=4, sticky="ew")
        ttk.Label(form, text="Descrição").grid(row=2, column=0, sticky="w", padx=4, pady=(6,0))
        ttk.Entry(form, textvariable=self.p_desc).grid(row=3, column=0, columnspan=5, padx=4, pady=4, sticky="ew")
        for i in range(5): form.columnconfigure(i, weight=1)
        actions = ttk.Frame(self.products_tab)
        actions.pack(fill="x", pady=4)
        ttk.Button(actions, text="Cadastrar produto", command=self.add_product).pack(side="left", padx=3)
        ttk.Button(actions, text="Salvar alterações", command=self.update_product).pack(side="left", padx=3)
        ttk.Button(actions, text="Excluir produto", command=self.delete_product).pack(side="left", padx=3)
        ttk.Button(actions, text="Limpar formulário", command=self.clear_product_form).pack(side="left", padx=3)

    def build_customers(self):
        ttk.Label(self.customers_tab, text="Cadastro de clientes", style="Title.TLabel").pack(anchor="w")
        form = ttk.LabelFrame(self.customers_tab, text="Novo cliente", padding=10)
        form.pack(fill="x", pady=12)
        self.c_name = tk.StringVar(); self.c_email = tk.StringVar(); self.c_phone = tk.StringVar()
        for i, (label, var) in enumerate([("Nome", self.c_name), ("E-mail", self.c_email), ("Telefone", self.c_phone)]):
            ttk.Label(form, text=label).grid(row=0, column=i, sticky="w", padx=5)
            ttk.Entry(form, textvariable=var, width=30).grid(row=1, column=i, padx=5, pady=5)
        ttk.Button(form, text="Cadastrar cliente", command=self.add_customer).grid(row=1, column=3, padx=8)
        cols = ("id","name","email","phone")
        self.customers_tree = ttk.Treeview(self.customers_tab, columns=cols, show="headings", height=15)
        for col, title, width in [("id","ID",60),("name","Nome",260),("email","E-mail",300),("phone","Telefone",180)]:
            self.customers_tree.heading(col, text=title); self.customers_tree.column(col, width=width)
        self.customers_tree.pack(fill="both", expand=True)
        ttk.Button(self.customers_tab, text="Excluir cliente selecionado", command=self.delete_customer).pack(anchor="w", pady=8)

    def build_cart(self):
        ttk.Label(self.cart_tab, text="Carrinho de compras", style="Title.TLabel").pack(anchor="w")
        top = ttk.Frame(self.cart_tab); top.pack(fill="x", pady=10)
        ttk.Label(top, text="Produto:").pack(side="left")
        self.cart_product = tk.StringVar()
        self.cart_product_combo = ttk.Combobox(top, textvariable=self.cart_product, width=55, state="readonly")
        self.cart_product_combo.pack(side="left", padx=6)
        ttk.Label(top, text="Quantidade:").pack(side="left")
        self.cart_qty = tk.StringVar(value="1")
        ttk.Entry(top, textvariable=self.cart_qty, width=6).pack(side="left", padx=6)
        ttk.Button(top, text="Adicionar ao carrinho", command=self.add_to_cart).pack(side="left", padx=4)
        cols=("title","qty","unit","subtotal")
        self.cart_tree=ttk.Treeview(self.cart_tab, columns=cols, show="headings", height=12)
        for col, title, width in [("title","Mangá",450),("qty","Quantidade",100),("unit","Preço unitário",130),("subtotal","Subtotal",140)]:
            self.cart_tree.heading(col,text=title); self.cart_tree.column(col,width=width,anchor="center" if col!="title" else "w")
        self.cart_tree.pack(fill="both", expand=True)
        bottom=ttk.Frame(self.cart_tab); bottom.pack(fill="x", pady=10)
        ttk.Button(bottom,text="Remover item selecionado",command=self.remove_cart_item).pack(side="left")
        ttk.Button(bottom,text="Esvaziar carrinho",command=self.clear_cart).pack(side="left", padx=6)
        self.cart_total_label=ttk.Label(bottom,text="Total: R$ 0,00",font=("Segoe UI",14,"bold"))
        self.cart_total_label.pack(side="right")
        checkout=ttk.LabelFrame(self.cart_tab,text="Finalizar pedido",padding=10); checkout.pack(fill="x")
        ttk.Label(checkout,text="Cliente:").pack(side="left")
        self.order_customer=tk.StringVar()
        self.customer_combo=ttk.Combobox(checkout,textvariable=self.order_customer,width=38,state="readonly")
        self.customer_combo.pack(side="left", padx=6)
        ttk.Button(checkout,text="Finalizar pedido",command=self.checkout).pack(side="left", padx=6)

    def build_orders(self):
        ttk.Label(self.orders_tab, text="Histórico de pedidos", style="Title.TLabel").pack(anchor="w")
        cols=("id","customer","date","total")
        self.orders_tree=ttk.Treeview(self.orders_tab,columns=cols,show="headings",height=17)
        for col,title,width in [("id","Pedido",70),("customer","Cliente",280),("date","Data",240),("total","Total",150)]:
            self.orders_tree.heading(col,text=title); self.orders_tree.column(col,width=width)
        self.orders_tree.pack(fill="both",expand=True,pady=10)
        ttk.Button(self.orders_tab,text="Atualizar histórico",command=self.refresh_orders).pack(anchor="w")

    def add_product(self):
        data=self.get_product_form()
        if not data: return
        self.conn.execute("INSERT INTO products(title,author,genre,price,stock,description) VALUES(?,?,?,?,?,?)",data)
        self.conn.commit(); self.clear_product_form(); self.refresh_all()
        messagebox.showinfo("Sucesso","Mangá cadastrado!")

    def get_product_form(self):
        title=self.p_title.get().strip()
        if not title:
            messagebox.showwarning("Validação","Informe o título do mangá."); return None
        try:
            price=float(self.p_price.get().replace(",","."))
            stock=int(self.p_stock.get())
            if price<0 or stock<0: raise ValueError
        except ValueError:
            messagebox.showwarning("Validação","Preço deve ser número positivo e estoque deve ser inteiro positivo."); return None
        return (title,self.p_author.get().strip(),self.p_genre.get().strip(),price,stock,self.p_desc.get().strip())

    def update_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Seleção","Selecione um produto na tabela."); return
        data=self.get_product_form()
        if not data: return
        self.conn.execute("UPDATE products SET title=?,author=?,genre=?,price=?,stock=?,description=? WHERE id=?",
                          (*data,self.selected_product_id))
        self.conn.commit(); self.clear_product_form(); self.refresh_all()
        messagebox.showinfo("Sucesso","Produto atualizado.")

    def delete_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Seleção","Selecione um produto na tabela."); return
        if not messagebox.askyesno("Confirmar","Excluir o produto selecionado?"): return
        try:
            self.conn.execute("DELETE FROM products WHERE id=?",(self.selected_product_id,))
            self.conn.commit()
        except sqlite3.IntegrityError:
            messagebox.showerror("Não foi possível excluir","Este mangá aparece em pedidos anteriores e não pode ser excluído.")
            return
        self.clear_product_form(); self.refresh_all()

    def clear_product_form(self):
        self.selected_product_id=None
        for var in (self.p_title,self.p_author,self.p_genre,self.p_price,self.p_stock,self.p_desc): var.set("")
        if hasattr(self,"products_tree"): self.products_tree.selection_remove(self.products_tree.selection())

    def on_product_select(self,event=None):
        selection=self.products_tree.selection()
        if not selection: return
        values=self.products_tree.item(selection[0],"values")
        self.selected_product_id=int(values[0])
        row=self.conn.execute("SELECT title,author,genre,price,stock,description FROM products WHERE id=?",(self.selected_product_id,)).fetchone()
        if row:
            for var,value in zip((self.p_title,self.p_author,self.p_genre,self.p_price,self.p_stock,self.p_desc),row):
                var.set(value if value is not None else "")

    def refresh_products(self):
        if not hasattr(self,"products_tree"): return
        query=self.product_search.get().strip().lower()
        for item in self.products_tree.get_children(): self.products_tree.delete(item)
        rows=self.conn.execute("SELECT id,title,author,genre,price,stock FROM products ORDER BY title").fetchall()
        for row in rows:
            if query and not any(query in str(v).lower() for v in row[1:4]): continue
            self.products_tree.insert("", "end", values=(row[0],row[1],row[2],row[3],f"R$ {row[4]:.2f}".replace(".",","),row[5]))

    def add_customer(self):
        name=self.c_name.get().strip()
        if not name:
            messagebox.showwarning("Validação","Informe o nome do cliente."); return
        self.conn.execute("INSERT INTO customers(name,email,phone) VALUES(?,?,?)",
                         (name,self.c_email.get().strip(),self.c_phone.get().strip()))
        self.conn.commit()
        self.c_name.set(""); self.c_email.set(""); self.c_phone.set("")
        self.refresh_all(); messagebox.showinfo("Sucesso","Cliente cadastrado.")

    def delete_customer(self):
        selection=self.customers_tree.selection()
        if not selection:
            messagebox.showwarning("Seleção","Selecione um cliente."); return
        cid=self.customers_tree.item(selection[0],"values")[0]
        used=self.conn.execute("SELECT COUNT(*) FROM orders WHERE customer_id=?",(cid,)).fetchone()[0]
        if used:
            messagebox.showwarning("Aviso","Cliente possui pedidos registrados e não pode ser excluído."); return
        if messagebox.askyesno("Confirmar","Excluir cliente selecionado?"):
            self.conn.execute("DELETE FROM customers WHERE id=?",(cid,)); self.conn.commit(); self.refresh_all()

    def refresh_customers(self):
        for item in self.customers_tree.get_children(): self.customers_tree.delete(item)
        rows=self.conn.execute("SELECT id,name,email,phone FROM customers ORDER BY name").fetchall()
        for row in rows: self.customers_tree.insert("", "end", values=row)
        self.customer_combo["values"]=[f"{r[0]} - {r[1]}" for r in rows]
        if self.customer_combo["values"] and not self.order_customer.get():
            self.order_customer.set(self.customer_combo["values"][0])

    def refresh_cart_products(self):
        rows=self.conn.execute("SELECT id,title,price,stock FROM products WHERE stock>0 ORDER BY title").fetchall()
        self.cart_product_combo["values"]=[f'{r[0]} - {r[1]} | R$ {r[2]:.2f} | estoque: {r[3]}' for r in rows]
        if rows and not self.cart_product.get(): self.cart_product.set(self.cart_product_combo["values"][0])

    def add_to_cart(self):
        choice=self.cart_product.get()
        if not choice:
            messagebox.showwarning("Carrinho","Cadastre produtos com estoque antes."); return
        try: qty=int(self.cart_qty.get())
        except ValueError:
            messagebox.showwarning("Quantidade","Informe uma quantidade inteira."); return
        if qty<=0:
            messagebox.showwarning("Quantidade","Quantidade deve ser maior que zero."); return
        pid=int(choice.split(" - ",1)[0])
        product=self.conn.execute("SELECT title,price,stock FROM products WHERE id=?",(pid,)).fetchone()
        if not product: return
        existing=next((x for x in self.cart if x["id"]==pid),None)
        already=existing["qty"] if existing else 0
        if qty+already>product[2]:
            messagebox.showwarning("Estoque insuficiente",f"Disponível: {product[2]} unidades."); return
        if existing: existing["qty"]+=qty
        else: self.cart.append({"id":pid,"title":product[0],"price":product[1],"qty":qty})
        self.refresh_cart(); self.cart_qty.set("1")

    def refresh_cart(self):
        for item in self.cart_tree.get_children(): self.cart_tree.delete(item)
        total=0
        for item in self.cart:
            subtotal=item["qty"]*item["price"]; total+=subtotal
            self.cart_tree.insert("", "end", values=(item["title"],item["qty"],f'R$ {item["price"]:.2f}'.replace(".",","),f'R$ {subtotal:.2f}'.replace(".",",")))
        self.cart_total_label.config(text=f"Total: R$ {total:.2f}".replace(".",","))

    def remove_cart_item(self):
        selection=self.cart_tree.selection()
        if not selection: return
        title=self.cart_tree.item(selection[0],"values")[0]
        self.cart=[item for item in self.cart if item["title"]!=title]
        self.refresh_cart()

    def clear_cart(self):
        self.cart=[]; self.refresh_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showwarning("Pedido","Carrinho vazio."); return
        customer_choice=self.order_customer.get()
        if not customer_choice:
            messagebox.showwarning("Cliente","Cadastre e selecione um cliente antes de finalizar."); return
        customer_id=int(customer_choice.split(" - ",1)[0])
        # Validate stock again and perform transaction
        try:
            with self.conn:
                for item in self.cart:
                    stock=self.conn.execute("SELECT stock FROM products WHERE id=?",(item["id"],)).fetchone()
                    if not stock or stock[0]<item["qty"]:
                        raise ValueError(f"Estoque insuficiente para {item['title']}.")
                total=sum(item["qty"]*item["price"] for item in self.cart)
                date=datetime.now().strftime("%d/%m/%Y %H:%M")
                cur=self.conn.execute("INSERT INTO orders(customer_id,date,total) VALUES(?,?,?)",(customer_id,date,total))
                order_id=cur.lastrowid
                for item in self.cart:
                    self.conn.execute("INSERT INTO order_items(order_id,product_id,title,quantity,unit_price) VALUES(?,?,?,?,?)",
                                     (order_id,item["id"],item["title"],item["qty"],item["price"]))
                    self.conn.execute("UPDATE products SET stock=stock-? WHERE id=?",(item["qty"],item["id"]))
        except ValueError as exc:
            messagebox.showwarning("Estoque",str(exc)); return
        self.clear_cart(); self.refresh_all()
        messagebox.showinfo("Pedido concluído",f"Pedido #{order_id} registrado com sucesso!\nTotal: R$ {total:.2f}".replace(".",","))

    def refresh_orders(self):
        for item in self.orders_tree.get_children(): self.orders_tree.delete(item)
        rows=self.conn.execute("""SELECT o.id, COALESCE(c.name,'Cliente não identificado'), o.date,o.total
                                 FROM orders o LEFT JOIN customers c ON c.id=o.customer_id
                                 ORDER BY o.id DESC""").fetchall()
        for row in rows:
            self.orders_tree.insert("", "end", values=(row[0],row[1],row[2],f"R$ {row[3]:.2f}".replace(".",",")))

    def refresh_dashboard(self):
        products=self.conn.execute("SELECT COUNT(*),COALESCE(SUM(stock),0) FROM products").fetchone()
        customers=self.conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        orders=self.conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        self.stat_labels["products"].config(text=str(products[0]))
        self.stat_labels["stock"].config(text=str(products[1]))
        self.stat_labels["customers"].config(text=str(customers))
        self.stat_labels["orders"].config(text=str(orders))

    def refresh_all(self):
        self.refresh_products()
        self.refresh_customers()
        self.refresh_cart_products()
        self.refresh_orders()
        self.refresh_dashboard()

    def close(self):
        self.conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root=tk.Tk()
    app=MangaStoreApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
