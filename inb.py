import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime
import re

class InventoryManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("进销存出入库管理系统")
        self.root.geometry("1200x800")
        
        # 初始化数据库
        self.init_database()
        
        # 创建主界面
        self.create_main_interface()
        
    def init_database(self):
        """初始化数据库表结构"""
        self.conn = sqlite3.connect('inventory.db')
        self.cursor = self.conn.cursor()
        
        # 供应商表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                landline TEXT,
                fax TEXT,
                email TEXT,
                address TEXT,
                bank_name TEXT,
                account_number TEXT,
                tax_number TEXT
            )
        ''')
        
        # 客户表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                landline TEXT,
                fax TEXT,
                email TEXT,
                address TEXT,
                bank_name TEXT,
                account_number TEXT,
                tax_number TEXT
            )
        ''')
        
        # 产品表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specification TEXT,
                unit TEXT,
                initial_stock REAL DEFAULT 0,
                minimum_stock REAL DEFAULT 0,
                current_stock REAL DEFAULT 0
            )
        ''')
        
        # 入库单表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchase_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT UNIQUE NOT NULL,
                supplier_id INTEGER,
                order_date TEXT,
                total_amount REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (supplier_id) REFERENCES suppliers (id)
            )
        ''')
        
        # 入库明细表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchase_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                product_id INTEGER,
                quantity REAL,
                unit_price REAL,
                amount REAL,
                remarks TEXT,
                FOREIGN KEY (order_id) REFERENCES purchase_orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # 销售单表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT UNIQUE NOT NULL,
                customer_id INTEGER,
                order_date TEXT,
                total_amount REAL DEFAULT 0,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')
        
        # 销售明细表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                product_id INTEGER,
                quantity REAL,
                unit_price REAL,
                amount REAL,
                remarks TEXT,
                FOREIGN KEY (order_id) REFERENCES sales_orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        self.conn.commit()
        
    def create_main_interface(self):
        """创建主界面"""
        # 创建菜单栏
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 基础资料菜单
        base_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="基础资料", menu=base_menu)
        base_menu.add_command(label="产品信息", command=self.show_products)
        base_menu.add_command(label="供应商资料", command=self.show_suppliers)
        base_menu.add_command(label="客户资料", command=self.show_customers)
        
        # 入库管理菜单
        purchase_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="入库管理", menu=purchase_menu)
        purchase_menu.add_command(label="入库单", command=self.show_purchase_order)
        purchase_menu.add_command(label="入库明细查询", command=self.show_purchase_query)
        
        # 销售管理菜单
        sales_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="销售管理", menu=sales_menu)
        sales_menu.add_command(label="销售单", command=self.show_sales_order)
        sales_menu.add_command(label="销售明细查询", command=self.show_sales_order)
        
        # 库存管理菜单
        stock_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="库存管理", menu=stock_menu)
        stock_menu.add_command(label="产品库存统计", command=self.show_stock_statistics)
        stock_menu.add_command(label="库存警示", command=self.show_stock_alert)
        
        # 对账管理菜单
        account_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="对账管理", menu=account_menu)
        account_menu.add_command(label="供应商对账单", command=self.show_supplier_statement)
        account_menu.add_command(label="客户对账单", command=self.show_customer_Statement)
        
        # 创建主工作区
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 显示欢迎信息
        welcome_label = ttk.Label(self.main_frame, text="欢迎使用进销存出入库管理系统", font=("Arial", 16))
        welcome_label.pack(pady=50)
        
    def clear_main_frame(self):
        """清空主工作区"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
            
    def show_products(self):
        """显示产品信息管理界面"""
        self.clear_main_frame()
        
        # 标题
        title_label = ttk.Label(self.main_frame, text="产品信息管理", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 按钮框架
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="添加产品", command=self.add_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑产品", command=self.edit_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除产品", command=self.delete_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="刷新", command=self.refresh_products).pack(side=tk.LEFT, padx=5)
        
        # 产品列表
        columns = ("ID", "产品名称", "规格型号", "单位", "期初库存", "最低库存", "当前库存")
        self.product_tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.product_tree.heading(col, text=col)
            self.product_tree.column(col, width=100, anchor=tk.CENTER)
        
        # 滚动条
        scrollbar_y = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.product_tree.yview)
        self.product_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.product_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_products()
        
    def refresh_products(self):
        """刷新产品列表"""
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
            
        self.cursor.execute("SELECT * FROM products")
        products = self.cursor.fetchall()
        
        for product in products:
            self.product_tree.insert("", tk.END, values=product)
            
    def add_product(self):
        """添加产品"""
        dialog = ProductDialog(self.root, "添加产品")
        if dialog.result:
            try:
                self.cursor.execute('''
                    INSERT INTO products (name, specification, unit, initial_stock, minimum_stock, current_stock)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', dialog.result)
                self.conn.commit()
                messagebox.showinfo("成功", "产品添加成功！")
                self.refresh_products()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"添加产品失败: {e}")
                
    def edit_product(self):
        """编辑产品"""
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要编辑的产品！")
            return
            
        item = self.product_tree.item(selected[0])
        values = item['values']
        
        dialog = ProductDialog(self.root, "编辑产品", values[1:])
        if dialog.result:
            try:
                self.cursor.execute('''
                    UPDATE products SET name=?, specification=?, unit=?, initial_stock=?, minimum_stock=?, current_stock=?
                    WHERE id=?
                ''', dialog.result + (values[0],))
                self.conn.commit()
                messagebox.showinfo("成功", "产品更新成功！")
                self.refresh_products()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"更新产品失败: {e}")
                
    def delete_product(self):
        """删除产品"""
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要删除的产品！")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的产品吗？"):
            item = self.product_tree.item(selected[0])
            product_id = item['values'][0]
            
            try:
                self.cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
                self.conn.commit()
                messagebox.showinfo("成功", "产品删除成功！")
                self.refresh_products()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"删除产品失败: {e}")
                
    def show_suppliers(self):
        """显示供应商管理界面"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="供应商资料管理", font=("Arial", 14))
        title_label.pack(pady=10)
        
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="添加供应商", command=self.add_supplier).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑供应商", command=self.edit_supplier).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除供应商", command=self.delete_supplier).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="刷新", command=self.refresh_suppliers).pack(side=tk.LEFT, padx=5)
        
        columns = ("ID", "供应商名称", "联系人", "联系电话", "地址", "邮箱")
        self.supplier_tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.supplier_tree.heading(col, text=col)
            self.supplier_tree.column(col, width=120, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.supplier_tree.yview)
        self.supplier_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.supplier_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_suppliers()
        
    def refresh_suppliers(self):
        """刷新供应商列表"""
        for item in self.supplier_tree.get_children():
            self.supplier_tree.delete(item)
            
        self.cursor.execute("SELECT id, name, contact_person, phone, address, email FROM suppliers")
        suppliers = self.cursor.fetchall()
        
        for supplier in suppliers:
            self.supplier_tree.insert("", tk.END, values=supplier)
            
    def add_supplier(self):
        """添加供应商"""
        dialog = SupplierDialog(self.root, "添加供应商")
        if dialog.result:
            try:
                self.cursor.execute('''
                    INSERT INTO suppliers (name, contact_person, phone, landline, fax, email, address, bank_name, account_number, tax_number)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', dialog.result)
                self.conn.commit()
                messagebox.showinfo("成功", "供应商添加成功！")
                self.refresh_suppliers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"添加供应商失败: {e}")
                
    def edit_supplier(self):
        """编辑供应商"""
        selected = self.supplier_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要编辑的供应商！")
            return
            
        item = self.supplier_tree.item(selected[0])
        supplier_id = item['values'][0]
        
        # 获取完整的供应商信息
        self.cursor.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,))
        supplier_data = self.cursor.fetchone()
        
        dialog = SupplierDialog(self.root, "编辑供应商", supplier_data[1:])
        if dialog.result:
            try:
                self.cursor.execute('''
                    UPDATE suppliers SET name=?, contact_person=?, phone=?, landline=?, fax=?, email=?, address=?, bank_name=?, account_number=?, tax_number=?
                    WHERE id=?
                ''', dialog.result + (supplier_id,))
                self.conn.commit()
                messagebox.showinfo("成功", "供应商更新成功！")
                self.refresh_suppliers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"更新供应商失败: {e}")
                
    def delete_supplier(self):
        """删除供应商"""
        selected = self.supplier_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要删除的供应商！")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的供应商吗？"):
            item = self.supplier_tree.item(selected[0])
            supplier_id = item['values'][0]
            
            try:
                self.cursor.execute("DELETE FROM suppliers WHERE id=?", (supplier_id,))
                self.conn.commit()
                messagebox.showinfo("成功", "供应商删除成功！")
                self.refresh_suppliers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"删除供应商失败: {e}")
                
    def show_customers(self):
        """显示客户管理界面"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="客户资料管理", font=("Arial", 14))
        title_label.pack(pady=10)
        
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="添加客户", command=self.add_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑客户", command=self.edit_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除客户", command=self.delete_customer).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="刷新", command=self.refresh_customers).pack(side=tk.LEFT, padx=5)
        
        columns = ("ID", "客户名称", "联系人", "联系电话", "地址", "邮箱")
        self.customer_tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.customer_tree.heading(col, text=col)
            self.customer_tree.column(col, width=120, anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.customer_tree.yview)
        self.customer_tree.configure(yscrollcommand=scrollbar_y.set)
        
        self.customer_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_customers()
        
    def refresh_customers(self):
        """刷新客户列表"""
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
            
        self.cursor.execute("SELECT id, name, contact_person, phone, address, email FROM customers")
        customers = self.cursor.fetchall()
        
        for customer in customers:
            self.customer_tree.insert("", tk.END, values=customer)
            
    def add_customer(self):
        """添加客户"""
        dialog = CustomerDialog(self.root, "添加客户")
        if dialog.result:
            try:
                self.cursor.execute('''
                    INSERT INTO customers (name, contact_person, phone, landline, fax, email, address, bank_name, account_number, tax_number)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', dialog.result)
                self.conn.commit()
                messagebox.showinfo("成功", "客户添加成功！")
                self.refresh_customers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"添加客户失败: {e}")
                
    def edit_customer(self):
        """编辑客户"""
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要编辑的客户！")
            return
            
        item = self.customer_tree.item(selected[0])
        customer_id = item['values'][0]
        
        self.cursor.execute("SELECT * FROM customers WHERE id=?", (customer_id,))
        customer_data = self.cursor.fetchone()
        
        dialog = CustomerDialog(self.root, "编辑客户", customer_data[1:])
        if dialog.result:
            try:
                self.cursor.execute('''
                    UPDATE customers SET name=?, contact_person=?, phone=?, landline=?, fax=?, email=?, address=?, bank_name=?, account_number=?, tax_number=?
                    WHERE id=?
                ''', dialog.result + (customer_id,))
                self.conn.commit()
                messagebox.showinfo("成功", "客户更新成功！")
                self.refresh_customers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"更新客户失败: {e}")
                
    def delete_customer(self):
        """删除客户"""
        selected = self.customer_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要删除的客户！")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的客户吗？"):
            item = self.customer_tree.item(selected[0])
            customer_id = item['values'][0]
            
            try:
                self.cursor.execute("DELETE FROM customers WHERE id=?", (customer_id,))
                self.conn.commit()
                messagebox.showinfo("成功", "客户删除成功！")
                self.refresh_customers()
            except sqlite3.Error as e:
                messagebox.showerror("错误", f"删除客户失败: {e}")

    def show_purchase_order(self):
        """显示入库单界面"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="采购入库单", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 入库单信息框架
        info_frame = ttk.LabelFrame(self.main_frame, text="入库单信息", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 第一行
        row1 = ttk.Frame(info_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="单号:").pack(side=tk.LEFT)
        self.purchase_order_no = ttk.Entry(row1, width=15)
        self.purchase_order_no.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="日期:").pack(side=tk.LEFT, padx=(20,0))
        self.purchase_date = ttk.Entry(row1, width=15)
        self.purchase_date.pack(side=tk.LEFT, padx=5)
        self.purchase_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 第二行
        row2 = ttk.Frame(info_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="供应商:").pack(side=tk.LEFT)
        self.purchase_supplier = ttk.Combobox(row2, width=30, state="readonly")
        self.purchase_supplier.pack(side=tk.LEFT, padx=5)
        self.load_suppliers_combo()
        
        # 按钮框架
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="新建", command=self.new_purchase_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="保存", command=self.save_purchase_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="查询", command=self.query_purchase_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除", command=self.delete_purchase_order).pack(side=tk.LEFT, padx=5)
        
        # 明细表格
        detail_frame = ttk.LabelFrame(self.main_frame, text="入库明细", padding=10)
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("序号", "物品名称", "规格型号", "单位", "数量", "单价", "金额", "备注")
        self.purchase_tree = ttk.Treeview(detail_frame, columns=columns, show="headings", height=10)
        
        for i, col in enumerate(columns):
            self.purchase_tree.heading(col, text=col)
            if col == "序号":
                self.purchase_tree.column(col, width=50, anchor=tk.CENTER)
            elif col in ["数量", "单价", "金额"]:
                self.purchase_tree.column(col, width=80, anchor=tk.E)
            else:
                self.purchase_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y2 = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.purchase_tree.yview)
        self.purchase_tree.configure(yscrollcommand=scrollbar_y2.set)
        
        self.purchase_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y2.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击编辑
        self.purchase_tree.bind("<Double-1>", self.edit_purchase_detail)
        
        # 合计框架
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(total_frame, text="合计:").pack(side=tk.RIGHT, padx=5)
        self.purchase_total = ttk.Label(total_frame, text="¥0.00", font=("Arial", 12, "bold"))
        self.purchase_total.pack(side=tk.RIGHT)
        
        # 添加明细按钮
        ttk.Button(total_frame, text="添加明细", command=self.add_purchase_detail).pack(side=tk.LEFT)
        ttk.Button(total_frame, text="删除明细", command=self.delete_purchase_detail).pack(side=tk.LEFT, padx=5)
        
        self.new_purchase_order()
        
    def load_suppliers_combo(self):
        """加载供应商到下拉框"""
        self.cursor.execute("SELECT id, name FROM suppliers")
        suppliers = self.cursor.fetchall()
        supplier_list = [f"{s[0]} - {s[1]}" for s in suppliers]
        self.purchase_supplier['values'] = supplier_list
        
    def new_purchase_order(self):
        """新建入库单"""
        # 生成新单号
        order_no = f"HR{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.purchase_order_no.delete(0, tk.END)
        self.purchase_order_no.insert(0, order_no)
        
        # 清空明细
        for item in self.purchase_tree.get_children():
            self.purchase_tree.delete(item)
            
        self.update_purchase_total()
        
    def add_purchase_detail(self):
        """添加入库明细"""
        dialog = PurchaseDetailDialog(self.root, "添加入库明细")
        if dialog.result:
            seq = len(self.purchase_tree.get_children()) + 1
            product_info = dialog.result
            values = (seq, product_info[1], product_info[2], product_info[3], 
                     product_info[4], product_info[5], product_info[6], product_info[7])
            self.purchase_tree.insert("", tk.END, values=values)
            self.update_purchase_total()
            
    def edit_purchase_detail(self, event):
        """编辑入库明细"""
        selected = self.purchase_tree.selection()
        if not selected:
            return
            
        item = self.purchase_tree.item(selected[0])
        values = item['values']
        
        # 准备编辑数据
        edit_data = (0, values[1], values[2], values[3], values[4], values[5], values[6], values[7])
        
        dialog = PurchaseDetailDialog(self.root, "编辑入库明细", edit_data)
        if dialog.result:
            product_info = dialog.result
            new_values = (values[0], product_info[1], product_info[2], product_info[3], 
                         product_info[4], product_info[5], product_info[6], product_info[7])
            
            # 更新树形控件中的值
            for i, col in enumerate(self.purchase_tree['columns']):
                self.purchase_tree.set(selected[0], col, new_values[i])
            
            self.update_purchase_total()
            
    def delete_purchase_detail(self):
        """删除入库明细"""
        selected = self.purchase_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要删除的明细！")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的明细吗？"):
            self.purchase_tree.delete(selected[0])
            # 重新编号
            for i, item in enumerate(self.purchase_tree.get_children()):
                self.purchase_tree.set(item, "序号", i + 1)
            self.update_purchase_total()
            
    def update_purchase_total(self):
        """更新入库单合计"""
        total = 0
        for item in self.purchase_tree.get_children():
            values = self.purchase_tree.item(item)['values']
            if len(values) > 6 and values[6]:
                try:
                    total += float(values[6])
                except ValueError:
                    pass
        self.purchase_total.config(text=f"¥{total:.2f}")
        
    def save_purchase_order(self):
        """保存入库单"""
        order_no = self.purchase_order_no.get().strip()
        order_date = self.purchase_date.get().strip()
        supplier_text = self.purchase_supplier.get()
        
        if not order_no:
            messagebox.showwarning("警告", "请输入单号！")
            return
            
        if not supplier_text:
            messagebox.showwarning("警告", "请选择供应商！")
            return
            
        supplier_id = int(supplier_text.split(' - ')[0])
        
        # 计算总金额
        total_amount = 0
        details = []
        for item in self.purchase_tree.get_children():
            values = self.purchase_tree.item(item)['values']
            if len(values) >= 8:
                # 根据产品名称查找产品ID
                self.cursor.execute("SELECT id FROM products WHERE name=?", (values[1],))
                product = self.cursor.fetchone()
                if product:
                    detail = {
                        'product_id': product[0],
                        'quantity': float(values[4]) if values[4] else 0,
                        'unit_price': float(values[5]) if values[5] else 0,
                        'amount': float(values[6]) if values[6] else 0,
                        'remarks': values[7] if values[7] else ''
                    }
                    details.append(detail)
                    total_amount += detail['amount']
        
        if not details:
            messagebox.showwarning("警告", "请添加入库明细！")
            return
            
        try:
            # 检查单号是否已存在
            self.cursor.execute("SELECT id FROM purchase_orders WHERE order_no=?", (order_no,))
            existing = self.cursor.fetchone()
            
            if existing:
                # 更新现有订单
                order_id = existing[0]
                self.cursor.execute('''
                    UPDATE purchase_orders SET supplier_id=?, order_date=?, total_amount=?
                    WHERE id=?
                ''', (supplier_id, order_date, total_amount, order_id))
                
                # 删除旧明细
                self.cursor.execute("DELETE FROM purchase_details WHERE order_id=?", (order_id,))
            else:
                # 创建新订单
                self.cursor.execute('''
                    INSERT INTO purchase_orders (order_no, supplier_id, order_date, total_amount)
                    VALUES (?, ?, ?, ?)
                ''', (order_no, supplier_id, order_date, total_amount))
                order_id = self.cursor.lastrowid
            
            # 插入明细
            for detail in details:
                self.cursor.execute('''
                    INSERT INTO purchase_details (order_id, product_id, quantity, unit_price, amount, remarks)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (order_id, detail['product_id'], detail['quantity'], detail['unit_price'], detail['amount'], detail['remarks']))
                
                # 更新库存
                self.cursor.execute('''
                    UPDATE products SET current_stock = current_stock + ?
                    WHERE id = ?
                ''', (detail['quantity'], detail['product_id']))
            
            self.conn.commit()
            messagebox.showinfo("成功", "入库单保存成功！")
            
        except sqlite3.Error as e:
            self.conn.rollback()
            messagebox.showerror("错误", f"保存入库单失败: {e}")
            
    def query_purchase_order(self):
        """查询入库单"""
        order_no = simpledialog.askstring("查询", "请输入要查询的单号:")
        if not order_no:
            return
            
        try:
            # 查询订单信息
            self.cursor.execute('''
                SELECT po.*, s.name FROM purchase_orders po
                LEFT JOIN suppliers s ON po.supplier_id = s.id
                WHERE po.order_no = ?
            ''', (order_no,))
            order = self.cursor.fetchone()
            
            if not order:
                messagebox.showinfo("提示", "未找到该单号的入库单！")
                return
                
            # 填充订单信息
            self.purchase_order_no.delete(0, tk.END)
            self.purchase_order_no.insert(0, order[1])
            self.purchase_date.delete(0, tk.END)
            self.purchase_date.insert(0, order[3])
            
            # 设置供应商
            supplier_text = f"{order[2]} - {order[6]}"
            self.purchase_supplier.set(supplier_text)
            
            # 清空并加载明细
            for item in self.purchase_tree.get_children():
                self.purchase_tree.delete(item)
                
            self.cursor.execute('''
                SELECT pd.*, p.name, p.specification, p.unit FROM purchase_details pd
                LEFT JOIN products p ON pd.product_id = p.id
                WHERE pd.order_id = ?
            ''', (order[0],))
            details = self.cursor.fetchall()
            
            for i, detail in enumerate(details):
                values = (i+1, detail[7], detail[8], detail[9], detail[2], detail[3], detail[4], detail[5])
                self.purchase_tree.insert("", tk.END, values=values)
                
            self.update_purchase_total()
            
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询入库单失败: {e}")
            
    def delete_purchase_order(self):
        """删除入库单"""
        order_no = self.purchase_order_no.get().strip()
        if not order_no:
            messagebox.showwarning("警告", "请输入要删除的单号！")
            return
            
        if not messagebox.askyesno("确认", f"确定要删除单号 {order_no} 的入库单吗？"):
            return
            
        try:
            # 查询订单信息
            self.cursor.execute("SELECT id FROM purchase_orders WHERE order_no=?", (order_no,))
            order = self.cursor.fetchone()
            
            if not order:
                messagebox.showinfo("提示", "未找到该单号的入库单！")
                return
                
            order_id = order[0]
            
            # 查询明细，回退库存
            self.cursor.execute('''
                SELECT product_id, quantity FROM purchase_details WHERE order_id=?
            ''', (order_id,))
            details = self.cursor.fetchall()
            
            for detail in details:
                self.cursor.execute('''
                    UPDATE products SET current_stock = current_stock - ?
                    WHERE id = ?
                ''', (detail[1], detail[0]))
            
            # 删除明细和订单
            self.cursor.execute("DELETE FROM purchase_details WHERE order_id=?", (order_id,))
            self.cursor.execute("DELETE FROM purchase_orders WHERE id=?", (order_id,))
            
            self.conn.commit()
            messagebox.showinfo("成功", "入库单删除成功！")
            self.new_purchase_order()
            
        except sqlite3.Error as e:
            self.conn.rollback()
            messagebox.showerror("错误", f"删除入库单失败: {e}")

    def show_sales_order(self):
        """显示销售单界面"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="销售出库单", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 销售单信息框架
        info_frame = ttk.LabelFrame(self.main_frame, text="销售单信息", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 第一行
        row1 = ttk.Frame(info_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="单号:").pack(side=tk.LEFT)
        self.sales_order_no = ttk.Entry(row1, width=15)
        self.sales_order_no.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="日期:").pack(side=tk.LEFT, padx=(20,0))
        self.sales_date = ttk.Entry(row1, width=15)
        self.sales_date.pack(side=tk.LEFT, padx=5)
        self.sales_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # 第二行
        row2 = ttk.Frame(info_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="客户:").pack(side=tk.LEFT)
        self.sales_customer = ttk.Combobox(row2, width=30, state="readonly")
        self.sales_customer.pack(side=tk.LEFT, padx=5)
        self.load_customers_combo()
        
        # 按钮框架
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="新建", command=self.new_sales_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="保存", command=self.save_sales_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="查询", command=self.query_sales_order).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除", command=self.delete_sales_order).pack(side=tk.LEFT, padx=5)
        
        # 明细表格
        detail_frame = ttk.LabelFrame(self.main_frame, text="销售明细", padding=10)
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("序号", "物品名称", "规格型号", "单位", "数量", "单价", "金额", "备注")
        self.sales_tree = ttk.Treeview(detail_frame, columns=columns, show="headings", height=10)
        
        for i, col in enumerate(columns):
            self.sales_tree.heading(col, text=col)
            if col == "序号":
                self.sales_tree.column(col, width=50, anchor=tk.CENTER)
            elif col in ["数量", "单价", "金额"]:
                self.sales_tree.column(col, width=80, anchor=tk.E)
            else:
                self.sales_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y3 = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.sales_tree.yview)
        self.sales_tree.configure(yscrollcommand=scrollbar_y3.set)
        
        self.sales_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y3.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击编辑
        self.sales_tree.bind("<Double-1>", self.edit_sales_detail)
        
        # 合计框架
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(total_frame, text="合计:").pack(side=tk.RIGHT, padx=5)
        self.sales_total = ttk.Label(total_frame, text="¥0.00", font=("Arial", 12, "bold"))
        self.sales_total.pack(side=tk.RIGHT)
        
        # 添加明细按钮
        ttk.Button(total_frame, text="添加明细", command=self.add_sales_detail).pack(side=tk.LEFT)
        ttk.Button(total_frame, text="删除明细", command=self.delete_sales_detail).pack(side=tk.LEFT, padx=5)
        
        self.new_sales_order()
        
    def load_customers_combo(self):
        """加载客户到下拉框"""
        self.cursor.execute("SELECT id, name FROM customers")
        customers = self.cursor.fetchall()
        customer_list = [f"{c[0]} - {c[1]}" for c in customers]
        self.sales_customer['values'] = customer_list
        
    def new_sales_order(self):
        """新建销售单"""
        # 生成新单号
        order_no = f"B{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.sales_order_no.delete(0, tk.END)
        self.sales_order_no.insert(0, order_no)
        
        # 清空明细
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)
            
        self.update_sales_total()
        
    def add_sales_detail(self):
        """添加销售明细"""
        dialog = SalesDetailDialog(self.root, "添加销售明细")
        if dialog.result:
            seq = len(self.sales_tree.get_children()) + 1
            product_info = dialog.result
            values = (seq, product_info[1], product_info[2], product_info[3], 
                     product_info[4], product_info[5], product_info[6], product_info[7])
            self.sales_tree.insert("", tk.END, values=values)
            self.update_sales_total()
            
    def edit_sales_detail(self, event):
        """编辑销售明细"""
        selected = self.sales_tree.selection()
        if not selected:
            return
            
        item = self.sales_tree.item(selected[0])
        values = item['values']
        
        # 准备编辑数据
        edit_data = (0, values[1], values[2], values[3], values[4], values[5], values[6], values[7])
        
        dialog = SalesDetailDialog(self.root, "编辑销售明细", edit_data)
        if dialog.result:
            product_info = dialog.result
            new_values = (values[0], product_info[1], product_info[2], product_info[3], 
                         product_info[4], product_info[5], product_info[6], product_info[7])
            
            # 更新树形控件中的值
            for i, col in enumerate(self.sales_tree['columns']):
                self.sales_tree.set(selected[0], col, new_values[i])
            
            self.update_sales_total()
            
    def delete_sales_detail(self):
        """删除销售明细"""
        selected = self.sales_tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请选择要删除的明细！")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的明细吗？"):
            self.sales_tree.delete(selected[0])
            # 重新编号
            for i, item in enumerate(self.sales_tree.get_children()):
                self.sales_tree.set(item, "序号", i + 1)
            self.update_sales_total()
            
    def update_sales_total(self):
        """更新销售单合计"""
        total = 0
        for item in self.sales_tree.get_children():
            values = self.sales_tree.item(item)['values']
            if len(values) > 6 and values[6]:
                try:
                    total += float(values[6])
                except ValueError:
                    pass
        self.sales_total.config(text=f"¥{total:.2f}")
        
    def save_sales_order(self):
        """保存销售单"""
        order_no = self.sales_order_no.get().strip()
        order_date = self.sales_date.get().strip()
        customer_text = self.sales_customer.get()
        
        if not order_no:
            messagebox.showwarning("警告", "请输入单号！")
            return
            
        if not customer_text:
            messagebox.showwarning("警告", "请选择客户！")
            return
            
        customer_id = int(customer_text.split(' - ')[0])
        
        # 计算总金额
        total_amount = 0
        details = []
        for item in self.sales_tree.get_children():
            values = self.sales_tree.item(item)['values']
            if len(values) >= 8:
                # 根据产品名称查找产品ID
                self.cursor.execute("SELECT id, current_stock FROM products WHERE name=?", (values[1],))
                product = self.cursor.fetchone()
                if product:
                    quantity = float(values[4]) if values[4] else 0
                    
                    # 检查库存是否足够
                    if quantity > product[1]:
                        messagebox.showwarning("警告", f"产品 {values[1]} 库存不足！当前库存：{product[1]}，需要：{quantity}")
                        return
                    
                    detail = {
                        'product_id': product[0],
                        'quantity': quantity,
                        'unit_price': float(values[5]) if values[5] else 0,
                        'amount': float(values[6]) if values[6] else 0,
                        'remarks': values[7] if values[7] else ''
                    }
                    details.append(detail)
                    total_amount += detail['amount']
        
        if not details:
            messagebox.showwarning("警告", "请添加销售明细！")
            return
            
        try:
            # 检查单号是否已存在
            self.cursor.execute("SELECT id FROM sales_orders WHERE order_no=?", (order_no,))
            existing = self.cursor.fetchone()
            
            if existing:
                # 更新现有订单 - 先回退原库存
                order_id = existing[0]
                self.cursor.execute('''
                    SELECT product_id, quantity FROM sales_details WHERE order_id=?
                ''', (order_id,))
                old_details = self.cursor.fetchall()
                
                for old_detail in old_details:
                    self.cursor.execute('''
                        UPDATE products SET current_stock = current_stock + ?
                        WHERE id = ?
                    ''', (old_detail[1], old_detail[0]))
                
                self.cursor.execute('''
                    UPDATE sales_orders SET customer_id=?, order_date=?, total_amount=?
                    WHERE id=?
                ''', (customer_id, order_date, total_amount, order_id))
                
                # 删除旧明细
                self.cursor.execute("DELETE FROM sales_details WHERE order_id=?", (order_id,))
            else:
                # 创建新订单
                self.cursor.execute('''
                    INSERT INTO sales_orders (order_no, customer_id, order_date, total_amount)
                    VALUES (?, ?, ?, ?)
                ''', (order_no, customer_id, order_date, total_amount))
                order_id = self.cursor.lastrowid
            
            # 插入明细
            for detail in details:
                self.cursor.execute('''
                    INSERT INTO sales_details (order_id, product_id, quantity, unit_price, amount, remarks)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (order_id, detail['product_id'], detail['quantity'], detail['unit_price'], detail['amount'], detail['remarks']))
                
                # 更新库存（减少）
                self.cursor.execute('''
                    UPDATE products SET current_stock = current_stock - ?
                    WHERE id = ?
                ''', (detail['quantity'], detail['product_id']))
            
            self.conn.commit()
            messagebox.showinfo("成功", "销售单保存成功！")
            
        except sqlite3.Error as e:
            self.conn.rollback()
            messagebox.showerror("错误", f"保存销售单失败: {e}")
    
    def query_sales_order(self):
        """查询销售单"""
        order_no = simpledialog.askstring("查询", "请输入要查询的单号:")
        if not order_no:
            return
            
        try:
            # 查询订单信息
            self.cursor.execute('''
                SELECT so.*, c.name FROM sales_orders so
                LEFT JOIN customers c ON so.customer_id = c.id
                WHERE so.order_no = ?
            ''', (order_no,))
            order = self.cursor.fetchone()
            
            if not order:
                messagebox.showinfo("提示", "未找到该单号的销售单！")
                return
                
            # 填充订单信息
            self.sales_order_no.delete(0, tk.END)
            self.sales_order_no.insert(0, order[1])
            self.sales_date.delete(0, tk.END)
            self.sales_date.insert(0, order[3])
            
            # 设置客户
            customer_text = f"{order[2]} - {order[6]}"
            self.sales_customer.set(customer_text)
            
            # 清空并加载明细
            for item in self.sales_tree.get_children():
                self.sales_tree.delete(item)
                
            self.cursor.execute('''
                SELECT sd.*, p.name, p.specification, p.unit FROM sales_details sd
                LEFT JOIN products p ON sd.product_id = p.id
                WHERE sd.order_id = ?
            ''', (order[0],))
            details = self.cursor.fetchall()
            
            for i, detail in enumerate(details):
                values = (i+1, detail[7], detail[8], detail[9], detail[2], detail[3], detail[4], detail[5])
                self.sales_tree.insert("", tk.END, values=values)
                
            self.update_sales_total()
            
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询销售单失败: {e}")
            
    def delete_sales_order(self):
        """删除销售单"""
        order_no = self.sales_order_no.get().strip()
        if not order_no:
            messagebox.showwarning("警告", "请输入要删除的单号！")
            return
            
        if not messagebox.askyesno("确认", f"确定要删除单号 {order_no} 的销售单吗？"):
            return
            
        try:
            # 查询订单信息
            self.cursor.execute("SELECT id FROM sales_orders WHERE order_no=?", (order_no,))
            order = self.cursor.fetchone()
            
            if not order:
                messagebox.showinfo("提示", "未找到该单号的销售单！")
                return
                
            order_id = order[0]
            
            # 查询明细，回退库存
            self.cursor.execute('''
                SELECT product_id, quantity FROM sales_details WHERE order_id=?
            ''', (order_id,))
            details = self.cursor.fetchall()
            
            for detail in details:
                self.cursor.execute('''
                    UPDATE products SET current_stock = current_stock + ?
                    WHERE id = ?
                ''', (detail[1], detail[0]))
            
            # 删除明细和订单
            self.cursor.execute("DELETE FROM sales_details WHERE order_id=?", (order_id,))
            self.cursor.execute("DELETE FROM sales_orders WHERE id=?", (order_id,))
            
            self.conn.commit()
            messagebox.showinfo("成功", "销售单删除成功！")
            self.new_sales_order()
            
        except sqlite3.Error as e:
            self.conn.rollback()
            messagebox.showerror("错误", f"删除销售单失败: {e}")

    def show_stock_statistics(self):
        """显示产品库存统计"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="产品库存统计", font=("Arial", 14))
        title_label.pack(pady=10)
        
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="刷新统计", command=self.refresh_stock_statistics).pack(side=tk.LEFT, padx=5)
        
        columns = ("序号", "物品名称", "规格型号", "单位", "期初库存", "入库数量", "销售数量", "库存数量", "最低库存")
        self.stock_tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.stock_tree.heading(col, text=col)
            if col == "序号":
                self.stock_tree.column(col, width=50, anchor=tk.CENTER)
            elif col in ["期初库存", "入库数量", "销售数量", "库存数量", "最低库存"]:
                self.stock_tree.column(col, width=80, anchor=tk.E)
            else:
                self.stock_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y4 = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.stock_tree.yview)
        self.stock_tree.configure(yscrollcommand=scrollbar_y4.set)
        
        self.stock_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y4.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_stock_statistics()
        
    def refresh_stock_statistics(self):
        """刷新库存统计"""
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)
            
        try:
            # 计算各产品的入库和销售数量
            self.cursor.execute('''
                SELECT 
                    p.id,
                    p.name,
                    p.specification,
                    p.unit,
                    p.initial_stock,
                    p.minimum_stock,
                    p.current_stock,
                    COALESCE(SUM(pd.quantity), 0) as total_purchase,
                    COALESCE(SUM(sd.quantity), 0) as total_sales
                FROM products p
                LEFT JOIN purchase_details pd ON p.id = pd.product_id
                LEFT JOIN sales_details sd ON p.id = sd.product_id
                GROUP BY p.id, p.name, p.specification, p.unit, p.initial_stock, p.minimum_stock, p.current_stock
                ORDER BY p.id
            ''')
            
            stats = self.cursor.fetchall()
            
            for i, stat in enumerate(stats):
                values = (
                    i + 1,
                    stat[1],  # 产品名称
                    stat[2] or "",  # 规格型号
                    stat[3] or "",  # 单位
                    f"{stat[4]:.2f}",  # 期初库存
                    f"{stat[7]:.2f}",  # 入库数量
                    f"{stat[8]:.2f}",  # 销售数量
                    f"{stat[6]:.2f}",  # 库存数量
                    f"{stat[5]:.2f}"   # 最低库存
                )
                
                # 如果库存低于最低库存，标红显示
                item_id = self.stock_tree.insert("", tk.END, values=values)
                if stat[6] < stat[5]:
                    self.stock_tree.set(item_id, "库存数量", f"{stat[6]:.2f} ⚠️")
                    
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"刷新库存统计失败: {e}")
            
    def show_stock_alert(self):
        """显示库存警示"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="库存警示 - 低于最低库存产品明细", font=("Arial", 14))
        title_label.pack(pady=10)
        
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="刷新", command=self.refresh_stock_alert).pack(side=tk.LEFT, padx=5)
        
        columns = ("序号", "物品名称", "规格型号", "单位", "期初库存", "入库数量", "销售数量", "库存数量", "最低库存", "建议采购量")
        self.alert_tree = ttk.Treeview(self.main_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.alert_tree.heading(col, text=col)
            if col == "序号":
                self.alert_tree.column(col, width=50, anchor=tk.CENTER)
            elif col in ["期初库存", "入库数量", "销售数量", "库存数量", "最低库存", "建议采购量"]:
                self.alert_tree.column(col, width=80, anchor=tk.E)
            else:
                self.alert_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y5 = ttk.Scrollbar(self.main_frame, orient=tk.VERTICAL, command=self.alert_tree.yview)
        self.alert_tree.configure(yscrollcommand=scrollbar_y5.set)
        
        self.alert_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y5.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.refresh_stock_alert()
        
    def refresh_stock_alert(self):
        """刷新库存警示"""
        for item in self.alert_tree.get_children():
            self.alert_tree.delete(item)
            
        try:
            # 查询库存低于最低库存的产品
            self.cursor.execute('''
                SELECT 
                    p.id,
                    p.name,
                    p.specification,
                    p.unit,
                    p.initial_stock,
                    p.minimum_stock,
                    p.current_stock,
                    COALESCE(SUM(pd.quantity), 0) as total_purchase,
                    COALESCE(SUM(sd.quantity), 0) as total_sales
                FROM products p
                LEFT JOIN purchase_details pd ON p.id = pd.product_id
                LEFT JOIN sales_details sd ON p.id = sd.product_id
                WHERE p.current_stock < p.minimum_stock
                GROUP BY p.id, p.name, p.specification, p.unit, p.initial_stock, p.minimum_stock, p.current_stock
                ORDER BY p.id
            ''')
            
            alerts = self.cursor.fetchall()
            
            for i, alert in enumerate(alerts):
                suggest_purchase = alert[5] - alert[6] + alert[5] * 0.2  # 建议采购量 = 缺口 + 20%安全库存
                
                values = (
                    i + 1,
                    alert[1],  # 产品名称
                    alert[2] or "",  # 规格型号
                    alert[3] or "",  # 单位
                    f"{alert[4]:.2f}",  # 期初库存
                    f"{alert[7]:.2f}",  # 入库数量
                    f"{alert[8]:.2f}",  # 销售数量
                    f"{alert[6]:.2f}",  # 库存数量
                    f"{alert[5]:.2f}",  # 最低库存
                    f"{suggest_purchase:.2f}"   # 建议采购量
                )
                
                self.alert_tree.insert("", tk.END, values=values)
                
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"刷新库存警示失败: {e}")

    def show_purchase_query(self):
        """显示入库明细查询"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="入库明细查询", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 查询条件框架
        query_frame = ttk.LabelFrame(self.main_frame, text="查询条件", padding=10)
        query_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 第一行
        row1 = ttk.Frame(query_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="起始日期:").pack(side=tk.LEFT)
        self.purchase_start_date = ttk.Entry(row1, width=12)
        self.purchase_start_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="结束日期:").pack(side=tk.LEFT, padx=(20,0))
        self.purchase_end_date = ttk.Entry(row1, width=12)
        self.purchase_end_date.pack(side=tk.LEFT, padx=5)
        
        # 第二行
        row2 = ttk.Frame(query_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="供应商:").pack(side=tk.LEFT)
        self.query_supplier = ttk.Combobox(row2, width=25, state="readonly")
        self.query_supplier.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row2, text="产品名称:").pack(side=tk.LEFT, padx=(20,0))
        self.query_product = ttk.Combobox(row2, width=20, state="readonly")
        self.query_product.pack(side=tk.LEFT, padx=5)
        
        # 加载查询条件数据
        self.load_query_data()
        
        # 查询按钮
        ttk.Button(query_frame, text="查询", command=self.execute_purchase_query).pack(pady=10)
        
        # 结果表格
        result_frame = ttk.LabelFrame(self.main_frame, text="查询结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("单据号码", "供应商", "联系人", "联系电话", "地址", "日期", "物品名称", "规格型号", "单位", "入库数量", "入库单价", "入库金额", "备注")
        self.purchase_query_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.purchase_query_tree.heading(col, text=col)
            if col in ["入库数量", "入库单价", "入库金额"]:
                self.purchase_query_tree.column(col, width=80, anchor=tk.E)
            else:
                self.purchase_query_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y6 = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.purchase_query_tree.yview)
        self.purchase_query_tree.configure(yscrollcommand=scrollbar_y6.set)
        
        self.purchase_query_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y6.pack(side=tk.RIGHT, fill=tk.Y)
        
    def load_query_data(self):
        """加载查询条件数据"""
        # 加载供应商
        self.cursor.execute("SELECT id, name FROM suppliers")
        suppliers = self.cursor.fetchall()
        supplier_list = [""] + [f"{s[0]} - {s[1]}" for s in suppliers]
        self.query_supplier['values'] = supplier_list
        
        # 加载产品
        self.cursor.execute("SELECT DISTINCT name FROM products")
        products = self.cursor.fetchall()
        product_list = [""] + [p[0] for p in products]
        self.query_product['values'] = product_list
        
    def execute_purchase_query(self):
        """执行入库明细查询"""
        for item in self.purchase_query_tree.get_children():
            self.purchase_query_tree.delete(item)
            
        # 构建查询条件
        conditions = []
        params = []
        
        start_date = self.purchase_start_date.get().strip()
        end_date = self.purchase_end_date.get().strip()
        supplier_text = self.query_supplier.get()
        product_name = self.query_product.get()
        
        if start_date:
            conditions.append("po.order_date >= ?")
            params.append(start_date)
            
        if end_date:
            conditions.append("po.order_date <= ?")
            params.append(end_date)
            
        if supplier_text:
            supplier_id = int(supplier_text.split(' - ')[0])
            conditions.append("po.supplier_id = ?")
            params.append(supplier_id)
            
        if product_name:
            conditions.append("p.name = ?")
            params.append(product_name)
        
        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)
            
        try:
            query = f'''
                SELECT 
                    po.order_no,
                    s.name,
                    s.contact_person,
                    s.phone,
                    s.address,
                    po.order_date,
                    p.name,
                    p.specification,
                    p.unit,
                    pd.quantity,
                    pd.unit_price,
                    pd.amount,
                    pd.remarks
                FROM purchase_orders po
                LEFT JOIN suppliers s ON po.supplier_id = s.id
                LEFT JOIN purchase_details pd ON po.id = pd.order_id
                LEFT JOIN products p ON pd.product_id = p.id
                {where_clause}
                ORDER BY po.order_date DESC, po.order_no
            '''
            
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()
            
            total_amount = 0
            for result in results:
                values = list(result)
                # 格式化数值
                if values[9]:  # 数量
                    values[9] = f"{values[9]:.2f}"
                if values[10]:  # 单价
                    values[10] = f"{values[10]:.2f}"
                if values[11]:  # 金额
                    values[11] = f"{values[11]:.2f}"
                    total_amount += result[11] if result[11] else 0
                    
                self.customer_statement_tree.insert("", tk.END, values=values)
                
            self.customer_statement_total.config(text=f"¥{total_amount:.2f}")
                
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询失败: {e}")

    def __del__(self):
        """析构函数，关闭数据库连接"""
        if hasattr(self, 'conn'):
            self.conn.close()


# 对话框类定义
class ProductDialog:
    def __init__(self, parent, title, initial_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建表单
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 产品名称
        ttk.Label(main_frame, text="产品名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(main_frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=(10, 0))
        
        # 规格型号
        ttk.Label(main_frame, text="规格型号:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.spec_entry = ttk.Entry(main_frame, width=30)
        self.spec_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # 单位
        ttk.Label(main_frame, text="单位:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.unit_entry = ttk.Entry(main_frame, width=30)
        self.unit_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # 期初库存
        ttk.Label(main_frame, text="期初库存:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.initial_stock_entry = ttk.Entry(main_frame, width=30)
        self.initial_stock_entry.grid(row=3, column=1, pady=5, padx=(10, 0))
        
        # 最低库存
        ttk.Label(main_frame, text="最低库存:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.min_stock_entry = ttk.Entry(main_frame, width=30)
        self.min_stock_entry.grid(row=4, column=1, pady=5, padx=(10, 0))
        
        # 当前库存
        ttk.Label(main_frame, text="当前库存:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.current_stock_entry = ttk.Entry(main_frame, width=30)
        self.current_stock_entry.grid(row=5, column=1, pady=5, padx=(10, 0))
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT, padx=10)
        
        # 填充初始数据
        if initial_data:
            self.name_entry.insert(0, initial_data[0] or "")
            self.spec_entry.insert(0, initial_data[1] or "")
            self.unit_entry.insert(0, initial_data[2] or "")
            self.initial_stock_entry.insert(0, str(initial_data[3] or 0))
            self.min_stock_entry.insert(0, str(initial_data[4] or 0))
            self.current_stock_entry.insert(0, str(initial_data[5] or 0))
            
        self.name_entry.focus()
        
    def ok_clicked(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("警告", "请输入产品名称！")
            return
            
        try:
            initial_stock = float(self.initial_stock_entry.get() or 0)
            min_stock = float(self.min_stock_entry.get() or 0)
            current_stock = float(self.current_stock_entry.get() or 0)
        except ValueError:
            messagebox.showerror("错误", "库存数量必须是数字！")
            return
            
        self.result = (
            name,
            self.spec_entry.get().strip(),
            self.unit_entry.get().strip(),
            initial_stock,
            min_stock,
            current_stock
        )
        self.dialog.destroy()
        
    def cancel_clicked(self):
        self.dialog.destroy()


class SupplierDialog:
    def __init__(self, parent, title, initial_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建表单
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("供应商名称:", "name"),
            ("联系人:", "contact_person"),
            ("联系电话:", "phone"),
            ("固定电话:", "landline"),
            ("传真:", "fax"),
            ("邮箱:", "email"),
            ("地址:", "address"),
            ("开户行:", "bank_name"),
            ("账号:", "account_number"),
            ("税号:", "tax_number")
        ]
        
        self.entries = {}
        for i, (label, field) in enumerate(fields):
            ttk.Label(main_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=3)
            entry = ttk.Entry(main_frame, width=40)
            entry.grid(row=i, column=1, pady=3, padx=(10, 0))
            self.entries[field] = entry
            
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT, padx=10)
        
        # 填充初始数据
        if initial_data:
            field_names = ["name", "contact_person", "phone", "landline", "fax", "email", "address", "bank_name", "account_number", "tax_number"]
            for i, field in enumerate(field_names):
                if i < len(initial_data) and initial_data[i]:
                    self.entries[field].insert(0, str(initial_data[i]))
            
        self.entries["name"].focus()
        
    def ok_clicked(self):
        name = self.entries["name"].get().strip()
        if not name:
            messagebox.showwarning("警告", "请输入供应商名称！")
            return
            
        self.result = tuple(entry.get().strip() for entry in self.entries.values())
        self.dialog.destroy()
        
    def cancel_clicked(self):
        self.dialog.destroy()


class CustomerDialog:
    def __init__(self, parent, title, initial_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建表单
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        fields = [
            ("客户名称:", "name"),
            ("联系人:", "contact_person"),
            ("联系电话:", "phone"),
            ("固定电话:", "landline"),
            ("传真:", "fax"),
            ("邮箱:", "email"),
            ("地址:", "address"),
            ("开户行:", "bank_name"),
            ("账号:", "account_number"),
            ("税号:", "tax_number")
        ]
        
        self.entries = {}
        for i, (label, field) in enumerate(fields):
            ttk.Label(main_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=3)
            entry = ttk.Entry(main_frame, width=40)
            entry.grid(row=i, column=1, pady=3, padx=(10, 0))
            self.entries[field] = entry
            
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT, padx=10)
        
        # 填充初始数据
        if initial_data:
            field_names = ["name", "contact_person", "phone", "landline", "fax", "email", "address", "bank_name", "account_number", "tax_number"]
            for i, field in enumerate(field_names):
                if i < len(initial_data) and initial_data[i]:
                    self.entries[field].insert(0, str(initial_data[i]))
            
        self.entries["name"].focus()
        
    def ok_clicked(self):
        name = self.entries["name"].get().strip()
        if not name:
            messagebox.showwarning("警告", "请输入客户名称！")
            return
            
        self.result = tuple(entry.get().strip() for entry in self.entries.values())
        self.dialog.destroy()
        
    def cancel_clicked(self):
        self.dialog.destroy()


class PurchaseDetailDialog:
    def __init__(self, parent, title, initial_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建表单
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 产品选择
        ttk.Label(main_frame, text="产品名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.product_combo = ttk.Combobox(main_frame, width=30, state="readonly")
        self.product_combo.grid(row=0, column=1, pady=5, padx=(10, 0))
        self.product_combo.bind("<<ComboboxSelected>>", self.on_product_selected)
        
        # 规格型号
        ttk.Label(main_frame, text="规格型号:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.spec_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.spec_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # 单位
        ttk.Label(main_frame, text="单位:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.unit_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.unit_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # 数量
        ttk.Label(main_frame, text="数量:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.quantity_entry = ttk.Entry(main_frame, width=30)
        self.quantity_entry.grid(row=3, column=1, pady=5, padx=(10, 0))
        self.quantity_entry.bind("<KeyRelease>", self.calculate_amount)
        
        # 单价
        ttk.Label(main_frame, text="单价:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.price_entry = ttk.Entry(main_frame, width=30)
        self.price_entry.grid(row=4, column=1, pady=5, padx=(10, 0))
        self.price_entry.bind("<KeyRelease>", self.calculate_amount)
        
        # 金额
        ttk.Label(main_frame, text="金额:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.amount_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.amount_entry.grid(row=5, column=1, pady=5, padx=(10, 0))
        
        # 备注
        ttk.Label(main_frame, text="备注:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.remarks_entry = ttk.Entry(main_frame, width=30)
        self.remarks_entry.grid(row=6, column=1, pady=5, padx=(10, 0))
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT, padx=10)
        
        # 加载产品列表
        self.load_products()
        
        # 填充初始数据
        if initial_data and len(initial_data) > 1:
            # 设置产品
            product_name = initial_data[1]
            for i, value in enumerate(self.product_combo['values']):
                if product_name in value:
                    self.product_combo.current(i)
                    self.on_product_selected(None)
                    break
            
            self.quantity_entry.insert(0, str(initial_data[4] or ""))
            self.price_entry.insert(0, str(initial_data[5] or ""))
            self.remarks_entry.insert(0, str(initial_data[7] or ""))
            self.calculate_amount()
            
        self.quantity_entry.focus()
        
    def load_products(self):
        """加载产品列表"""
        import sqlite3
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, specification, unit FROM products")
        products = cursor.fetchall()
        conn.close()
        
        product_list = [f"{p[0]} - {p[1]} ({p[2]})" for p in products]
        self.product_combo['values'] = product_list
        self.products_data = {f"{p[0]} - {p[1]} ({p[2]})": p for p in products}
        
    def on_product_selected(self, event):
        """产品选择事件"""
        selected = self.product_combo.get()
        if selected in self.products_data:
            product = self.products_data[selected]
            
            self.spec_entry.config(state="normal")
            self.spec_entry.delete(0, tk.END)
            self.spec_entry.insert(0, product[2] or "")
            self.spec_entry.config(state="readonly")
            
            self.unit_entry.config(state="normal")
            self.unit_entry.delete(0, tk.END)
            self.unit_entry.insert(0, product[3] or "")
            self.unit_entry.config(state="readonly")
            
    def calculate_amount(self, event=None):
        """计算金额"""
        try:
            quantity = float(self.quantity_entry.get() or 0)
            price = float(self.price_entry.get() or 0)
            amount = quantity * price
            
            self.amount_entry.config(state="normal")
            self.amount_entry.delete(0, tk.END)
            self.amount_entry.insert(0, f"{amount:.2f}")
            self.amount_entry.config(state="readonly")
        except ValueError:
            self.amount_entry.config(state="normal")
            self.amount_entry.delete(0, tk.END)
            self.amount_entry.insert(0, "0.00")
            self.amount_entry.config(state="readonly")
            
    def ok_clicked(self):
        selected = self.product_combo.get()
        if not selected:
            messagebox.showwarning("警告", "请选择产品！")
            return
            
        try:
            quantity = float(self.quantity_entry.get() or 0)
            price = float(self.price_entry.get() or 0)
            amount = float(self.amount_entry.get() or 0)
        except ValueError:
            messagebox.showerror("错误", "数量和单价必须是数字！")
            return
            
        if quantity <= 0:
            messagebox.showwarning("警告", "数量必须大于0！")
            return
            
        product = self.products_data[selected]
        
        self.result = (
            product[0],  # product_id
            product[1],  # name
            product[2] or "",  # specification
            product[3] or "",  # unit
            quantity,
            price,
            amount,
            self.remarks_entry.get().strip()
        )
        self.dialog.destroy()
        
    def cancel_clicked(self):
        self.dialog.destroy()


class SalesDetailDialog:
    def __init__(self, parent, title, initial_data=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建表单
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 产品选择
        ttk.Label(main_frame, text="产品名称:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.product_combo = ttk.Combobox(main_frame, width=30, state="readonly")
        self.product_combo.grid(row=0, column=1, pady=5, padx=(10, 0))
        self.product_combo.bind("<<ComboboxSelected>>", self.on_product_selected)
        
        # 规格型号
        ttk.Label(main_frame, text="规格型号:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.spec_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.spec_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # 单位
        ttk.Label(main_frame, text="单位:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.unit_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.unit_entry.grid(row=2, column=1, pady=5, padx=(10, 0))
        
        # 当前库存显示
        ttk.Label(main_frame, text="当前库存:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.stock_label = ttk.Label(main_frame, text="0.00", foreground="blue")
        self.stock_label.grid(row=3, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # 数量
        ttk.Label(main_frame, text="数量:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.quantity_entry = ttk.Entry(main_frame, width=30)
        self.quantity_entry.grid(row=4, column=1, pady=5, padx=(10, 0))
        self.quantity_entry.bind("<KeyRelease>", self.calculate_amount)
        
        # 单价
        ttk.Label(main_frame, text="单价:").grid(row=5, column=0, sticky=tk.W, pady=5)
        self.price_entry = ttk.Entry(main_frame, width=30)
        self.price_entry.grid(row=5, column=1, pady=5, padx=(10, 0))
        self.price_entry.bind("<KeyRelease>", self.calculate_amount)
        
        # 金额
        ttk.Label(main_frame, text="金额:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.amount_entry = ttk.Entry(main_frame, width=30, state="readonly")
        self.amount_entry.grid(row=6, column=1, pady=5, padx=(10, 0))
        
        # 备注
        ttk.Label(main_frame, text="备注:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.remarks_entry = ttk.Entry(main_frame, width=30)
        self.remarks_entry.grid(row=7, column=1, pady=5, padx=(10, 0))
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT, padx=10)
        
        # 加载产品列表
        self.load_products()
        
        # 填充初始数据
        if initial_data and len(initial_data) > 1:
            # 设置产品
            product_name = initial_data[1]
            for i, value in enumerate(self.product_combo['values']):
                if product_name in value:
                    self.product_combo.current(i)
                    self.on_product_selected(None)
                    break
            
            self.quantity_entry.insert(0, str(initial_data[4] or ""))
            self.price_entry.insert(0, str(initial_data[5] or ""))
            self.remarks_entry.insert(0, str(initial_data[7] or ""))
            self.calculate_amount()
            
        self.quantity_entry.focus()
        
    def load_products(self):
        """加载产品列表"""
        import sqlite3
        conn = sqlite3.connect('inventory.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, specification, unit, current_stock FROM products")
        products = cursor.fetchall()
        conn.close()
        
        product_list = [f"{p[0]} - {p[1]} ({p[2]})" for p in products]
        self.product_combo['values'] = product_list
        self.products_data = {f"{p[0]} - {p[1]} ({p[2]})": p for p in products}
        
    def on_product_selected(self, event):
        """产品选择事件"""
        selected = self.product_combo.get()
        if selected in self.products_data:
            product = self.products_data[selected]
            
            self.spec_entry.config(state="normal")
            self.spec_entry.delete(0, tk.END)
            self.spec_entry.insert(0, product[2] or "")
            self.spec_entry.config(state="readonly")
            
            self.unit_entry.config(state="normal")
            self.unit_entry.delete(0, tk.END)
            self.unit_entry.insert(0, product[3] or "")
            self.unit_entry.config(state="readonly")
            
            # 显示当前库存
            self.stock_label.config(text=f"{product[4]:.2f}")
            
    def calculate_amount(self, event=None):
        """计算金额"""
        try:
            quantity = float(self.quantity_entry.get() or 0)
            price = float(self.price_entry.get() or 0)
            amount = quantity * price
            
            self.amount_entry.config(state="normal")
            self.amount_entry.delete(0, tk.END)
            self.amount_entry.insert(0, f"{amount:.2f}")
            self.amount_entry.config(state="readonly")
        except ValueError:
            self.amount_entry.config(state="normal")
            self.amount_entry.delete(0, tk.END)
            self.amount_entry.insert(0, "0.00")
            self.amount_entry.config(state="readonly")
            
    def ok_clicked(self):
        selected = self.product_combo.get()
        if not selected:
            messagebox.showwarning("警告", "请选择产品！")
            return
            
        try:
            quantity = float(self.quantity_entry.get() or 0)
            price = float(self.price_entry.get() or 0)
            amount = float(self.amount_entry.get() or 0)
        except ValueError:
            messagebox.showerror("错误", "数量和单价必须是数字！")
            return
            
        if quantity <= 0:
            messagebox.showwarning("警告", "数量必须大于0！")
            return
            
        product = self.products_data[selected]
        
        # 检查库存
        if quantity > product[4]:
            messagebox.showwarning("警告", f"库存不足！当前库存：{product[4]:.2f}，需要：{quantity:.2f}")
            return
            
        self.result = (
            product[0],  # product_id
            product[1],  # name
            product[2] or "",  # specification
            product[3] or "",  # unit
            quantity,
            price,
            amount,
            self.remarks_entry.get().strip()
        )
        self.dialog.destroy()
        
    def cancel_clicked(self):
        self.dialog.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryManagementSystem(root)
    root.mainloop()
            
#            for result in results:
#                values = list(result)
#                # 格式化数值
#                if values[9]:  # 数量
#                    values[9] = f"{values[9]:.2f}"
#                if values[10]:  # 单价
#                    values[10] = f"{values[10]:.2f}"
#                if values[11]:  # 金额
#                    values[11] = f"{values[11]:.2f}"
#                    
#                self.purchase_query_tree.insert("", tk.END, values=values)
                
#        except sqlite3.Error as e:
#            messagebox.showerror("错误", f"查询失败: {e}")

    def show_sales_query(self):
        """显示销售明细查询"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="销售明细查询", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 查询条件框架
        query_frame = ttk.LabelFrame(self.main_frame, text="查询条件", padding=10)
        query_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 第一行
        row1 = ttk.Frame(query_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="起始日期:").pack(side=tk.LEFT)
        self.sales_start_date = ttk.Entry(row1, width=12)
        self.sales_start_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="结束日期:").pack(side=tk.LEFT, padx=(20,0))
        self.sales_end_date = ttk.Entry(row1, width=12)
        self.sales_end_date.pack(side=tk.LEFT, padx=5)
        
        # 第二行
        row2 = ttk.Frame(query_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="客户:").pack(side=tk.LEFT)
        self.query_customer = ttk.Combobox(row2, width=25, state="readonly")
        self.query_customer.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row2, text="产品名称:").pack(side=tk.LEFT, padx=(20,0))
        self.query_sales_product = ttk.Combobox(row2, width=20, state="readonly")
        self.query_sales_product.pack(side=tk.LEFT, padx=5)
        
        # 加载查询条件数据
        self.load_sales_query_data()
        
        # 查询按钮
        ttk.Button(query_frame, text="查询", command=self.execute_sales_query).pack(pady=10)
        
        # 结果表格
        result_frame = ttk.LabelFrame(self.main_frame, text="查询结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("单据号码", "客户", "联系人", "联系电话", "地址", "日期", "物品名称", "规格型号", "单位", "销售数量", "销售单价", "销售金额", "备注")
        self.sales_query_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.sales_query_tree.heading(col, text=col)
            if col in ["销售数量", "销售单价", "销售金额"]:
                self.sales_query_tree.column(col, width=80, anchor=tk.E)
            else:
                self.sales_query_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y7 = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.sales_query_tree.yview)
        self.sales_query_tree.configure(yscrollcommand=scrollbar_y7.set)
        
        self.sales_query_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y7.pack(side=tk.RIGHT, fill=tk.Y)
        
    def load_sales_query_data(self):
        """加载销售查询条件数据"""
        # 加载客户
        self.cursor.execute("SELECT id, name FROM customers")
        customers = self.cursor.fetchall()
        customer_list = [""] + [f"{c[0]} - {c[1]}" for c in customers]
        self.query_customer['values'] = customer_list
        
        # 加载产品
        self.cursor.execute("SELECT DISTINCT name FROM products")
        products = self.cursor.fetchall()
        product_list = [""] + [p[0] for p in products]
        self.query_sales_product['values'] = product_list
        
    def execute_sales_query(self):
        """执行销售明细查询"""
        for item in self.sales_query_tree.get_children():
            self.sales_query_tree.delete(item)
            
        # 构建查询条件
        conditions = []
        params = []
        
        start_date = self.sales_start_date.get().strip()
        end_date = self.sales_end_date.get().strip()
        customer_text = self.query_customer.get()
        product_name = self.query_sales_product.get()
        
        if start_date:
            conditions.append("so.order_date >= ?")
            params.append(start_date)
            
        if end_date:
            conditions.append("so.order_date <= ?")
            params.append(end_date)
            
        if customer_text:
            customer_id = int(customer_text.split(' - ')[0])
            conditions.append("so.customer_id = ?")
            params.append(customer_id)
            
        if product_name:
            conditions.append("p.name = ?")
            params.append(product_name)
        
        where_clause = ""
        if conditions:
            where_clause = "WHERE " + " AND ".join(conditions)
            
        try:
            query = f'''
                SELECT 
                    so.order_no,
                    c.name,
                    c.contact_person,
                    c.phone,
                    c.address,
                    so.order_date,
                    p.name,
                    p.specification,
                    p.unit,
                    sd.quantity,
                    sd.unit_price,
                    sd.amount,
                    sd.remarks
                FROM sales_orders so
                LEFT JOIN customers c ON so.customer_id = c.id
                LEFT JOIN sales_details sd ON so.id = sd.order_id
                LEFT JOIN products p ON sd.product_id = p.id
                {where_clause}
                ORDER BY so.order_date DESC, so.order_no
            '''
            
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()
            
            for result in results:
                values = list(result)
                # 格式化数值
                if values[9]:  # 数量
                    values[9] = f"{values[9]:.2f}"
                if values[10]:  # 单价
                    values[10] = f"{values[10]:.2f}"
                if values[11]:  # 金额
                    values[11] = f"{values[11]:.2f}"
                    
                self.sales_query_tree.insert("", tk.END, values=values)
                
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询失败: {e}")

    def show_supplier_statement(self):
        """显示供应商对账单"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="供应商对账单", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 查询条件框架
        query_frame = ttk.LabelFrame(self.main_frame, text="查询条件", padding=10)
        query_frame.pack(fill=tk.X, padx=10, pady=5)
        
        row1 = ttk.Frame(query_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="供应商:").pack(side=tk.LEFT)
        self.statement_supplier = ttk.Combobox(row1, width=30, state="readonly")
        self.statement_supplier.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="起始日期:").pack(side=tk.LEFT, padx=(20,0))
        self.statement_start_date = ttk.Entry(row1, width=12)
        self.statement_start_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="结束日期:").pack(side=tk.LEFT, padx=(20,0))
        self.statement_end_date = ttk.Entry(row1, width=12)
        self.statement_end_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(row1, text="查询", command=self.execute_supplier_statement).pack(side=tk.LEFT, padx=20)
        
        # 加载供应商数据
        self.cursor.execute("SELECT id, name FROM suppliers")
        suppliers = self.cursor.fetchall()
        supplier_list = [f"{s[0]} - {s[1]}" for s in suppliers]
        self.statement_supplier['values'] = supplier_list
        
        # 结果表格
        result_frame = ttk.LabelFrame(self.main_frame, text="对账明细", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("单据号码", "供应商", "联系人", "联系电话", "地址", "日期", "物品名称", "规格型号", "单位", "入库数量", "入库单价", "入库金额", "备注")
        self.supplier_statement_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.supplier_statement_tree.heading(col, text=col)
            if col in ["入库数量", "入库单价", "入库金额"]:
                self.supplier_statement_tree.column(col, width=80, anchor=tk.E)
            else:
                self.supplier_statement_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y8 = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.supplier_statement_tree.yview)
        self.supplier_statement_tree.configure(yscrollcommand=scrollbar_y8.set)
        
        self.supplier_statement_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y8.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 合计框架
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(total_frame, text="合计金额:").pack(side=tk.RIGHT, padx=5)
        self.supplier_statement_total = ttk.Label(total_frame, text="¥0.00", font=("Arial", 12, "bold"))
        self.supplier_statement_total.pack(side=tk.RIGHT)
        
    def execute_supplier_statement(self):
        """执行供应商对账单查询"""
        for item in self.supplier_statement_tree.get_children():
            self.supplier_statement_tree.delete(item)
            
        supplier_text = self.statement_supplier.get()
        start_date = self.statement_start_date.get().strip()
        end_date = self.statement_end_date.get().strip()
        
        if not supplier_text:
            messagebox.showwarning("警告", "请选择供应商！")
            return
            
        supplier_id = int(supplier_text.split(' - ')[0])
        
        # 构建查询条件
        conditions = ["po.supplier_id = ?"]
        params = [supplier_id]
        
        if start_date:
            conditions.append("po.order_date >= ?")
            params.append(start_date)
            
        if end_date:
            conditions.append("po.order_date <= ?")
            params.append(end_date)
        
        where_clause = "WHERE " + " AND ".join(conditions)
            
        try:
            query = f'''
                SELECT 
                    po.order_no,
                    s.name,
                    s.contact_person,
                    s.phone,
                    s.address,
                    po.order_date,
                    p.name,
                    p.specification,
                    p.unit,
                    pd.quantity,
                    pd.unit_price,
                    pd.amount,
                    pd.remarks
                FROM purchase_orders po
                LEFT JOIN suppliers s ON po.supplier_id = s.id
                LEFT JOIN purchase_details pd ON po.id = pd.order_id
                LEFT JOIN products p ON pd.product_id = p.id
                {where_clause}
                ORDER BY po.order_date DESC, po.order_no
            '''
            
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()
            
            total_amount = 0
            for result in results:
                values = list(result)
                # 格式化数值
                if values[9]:  # 数量
                    values[9] = f"{values[9]:.2f}"
                if values[10]:  # 单价
                    values[10] = f"{values[10]:.2f}"
                if values[11]:  # 金额
                    values[11] = f"{values[11]:.2f}"
                    total_amount += result[11] if result[11] else 0
                    
                self.supplier_statement_tree.insert("", tk.END, values=values)
                
            self.supplier_statement_total.config(text=f"¥{total_amount:.2f}")
                
        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询失败: {e}")

    def show_customer_Statement(self):
        """显示客户对账单"""
        self.clear_main_frame()
        
        title_label = ttk.Label(self.main_frame, text="客户对账单", font=("Arial", 14))
        title_label.pack(pady=10)
        
        # 查询条件框架
        query_frame = ttk.LabelFrame(self.main_frame, text="查询条件", padding=10)
        query_frame.pack(fill=tk.X, padx=10, pady=5)
        
        row1 = ttk.Frame(query_frame)
        row1.pack(fill=tk.X, pady=2)
        
        ttk.Label(row1, text="客户:").pack(side=tk.LEFT)
        self.statement_customer = ttk.Combobox(row1, width=30, state="readonly")
        self.statement_customer.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="起始日期:").pack(side=tk.LEFT, padx=(20,0))
        self.customer_statement_start_date = ttk.Entry(row1, width=12)
        self.customer_statement_start_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="结束日期:").pack(side=tk.LEFT, padx=(20,0))
        self.customer_statement_end_date = ttk.Entry(row1, width=12)
        self.customer_statement_end_date.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(row1, text="查询", command=self.execute_customer_statement).pack(side=tk.LEFT, padx=20)
        
        # 加载客户数据
        self.cursor.execute("SELECT id, name FROM customers")
        customers = self.cursor.fetchall()
        customer_list = [f"{c[0]} - {c[1]}" for c in customers]
        self.statement_customer['values'] = customer_list
        
        # 结果表格
        result_frame = ttk.LabelFrame(self.main_frame, text="对账明细", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        columns = ("单据号码", "客户", "联系人", "联系电话", "地址", "日期", "物品名称", "规格型号", "单位", "销售数量", "销售单价", "销售金额", "备注")
        self.customer_statement_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.customer_statement_tree.heading(col, text=col)
            if col in ["销售数量", "销售单价", "销售金额"]:
                self.customer_statement_tree.column(col, width=80, anchor=tk.E)
            else:
                self.customer_statement_tree.column(col, width=100, anchor=tk.CENTER)
        
        scrollbar_y9 = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.customer_statement_tree.yview)
        self.customer_statement_tree.configure(yscrollcommand=scrollbar_y9.set)
        
        self.customer_statement_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y9.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 合计框架
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(total_frame, text="合计金额:").pack(side=tk.RIGHT, padx=5)
        self.customer_statement_total = ttk.Label(total_frame, text="¥0.00", font=("Arial", 12, "bold"))
        self.customer_statement_total.pack(side=tk.RIGHT)
        
    def execute_customer_statement(self):
        """执行客户对账单查询"""
        for item in self.customer_statement_tree.get_children():
            self.customer_statement_tree.delete(item)
            
        customer_text = self.statement_customer.get()
        start_date = self.customer_statement_start_date.get().strip()
        end_date = self.customer_statement_end_date.get().strip()
        
        if not customer_text:
            messagebox.showwarning("警告", "请选择客户！")
            return
            
        customer_id = int(customer_text.split(' - ')[0])
        
        # 构建查询条件
        conditions = ["so.customer_id = ?"]
        params = [customer_id]
        
        if start_date:
            conditions.append("so.order_date >= ?")
            params.append(start_date)
            
        if end_date:
            conditions.append("so.order_date <= ?")
            params.append(end_date)
        
        where_clause = "WHERE " + " AND ".join(conditions)
            
        try:
            query = f'''
                SELECT 
                    so.order_no,
                    c.name,
                    c.contact_person,
                    c.phone,
                    c.address,
                    so.order_date,
                    p.name,
                    p.specification,
                    p.unit,
                    sd.quantity,
                    sd.unit_price,
                    sd.amount,
                    sd.remarks
                FROM sales_orders so
                LEFT JOIN customers c ON so.customer_id = c.id
                LEFT JOIN sales_details sd ON so.id = sd.order_id
                LEFT JOIN products p ON sd.product_id = p.id
                {where_clause}
                ORDER BY so.order_date DESC, so.order_no
            '''
            
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()

        except sqlite3.Error as e:
            messagebox.showerror("错误", f"查询失败: {e}")       