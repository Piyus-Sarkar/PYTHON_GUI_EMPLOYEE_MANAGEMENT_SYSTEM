import tkinter as tk
from tkinter import ttk,messagebox
import mysql.connector as mysql

def connect_db():
    try:
        conn=mysql.connect(host="localhost",user="root",password="",database="ems")
        return conn
    except mysql.Error as e:
        messagebox.showerror("Database Error",str(e))
        return None

class EMSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Employee Management system")
        self.geometry("1470x620")
        self.configure(bg="#FFFFDB")
        self.conn=connect_db()
        self.var_empid=tk.StringVar()
        self.var_empname=tk.StringVar()
        self.var_basic=tk.StringVar()
        self.var_ta=tk.StringVar()
        self.var_da=tk.StringVar()
        self.var_gross=tk.StringVar()
        self.var_pf=tk.StringVar()
        self.var_it=tk.StringVar()
        self.var_net=tk.StringVar()
        self.var_search=tk.StringVar()
        self.create_widgets()
        self.refresh_table()
        self.protocol("WM_DELETE_WINDOW",self.on_close)

    def create_widgets(self):
        header=tk.Label(self,text="Employee Management System",font=("Segoe UI",18,"bold"),bg="#0C5252",fg="white",pady=8)
        header.pack(fill="x")
        left_frame=tk.Frame(self,bg="#FFFFDB")
        left_frame.place(x=10,y=100,width=420,height=400)
        right_frame=tk.Frame(self,bg="#ffffd8")
        right_frame.place(x=440,y=60,width=1010,height=540)
        form=tk.Frame(left_frame,bg="#FFFFDB")
        form.pack(padx=10,pady=10)

        fields=[
            ("Employee ID:",self.var_empid),
            ("Employee Name:",self.var_empname),
            ("Basic Salary:",self.var_basic),
            ("TA:",self.var_ta),
            ("DA:",self.var_da),
            ("Gross Salary:",self.var_gross),
            ("PF:",self.var_pf),
            ("IT:",self.var_it),
            ("Net Salary:",self.var_net)
            ]

        for i,(text,var) in enumerate(fields):
            tk.Label(form,text=text,width=15,anchor="e",bg="#ffffd8",font=("Verdana",10)).grid(row=i,column=0,padx=5,pady=6)
            ent=tk.Entry(form,textvariable=var,width=30,font=("Verdana",10))
            ent.grid(row=i,column=1,padx=5,pady=6)

            if text!="Employee Name:" and text!= "Basic Salary:":
                ent.config(state="readonly")
            if text=="Basic Salary:":
                ent.bind("<KeyRelease>",lambda e:self.calculate())

        btn_frame=tk.Frame(left_frame,bg="#ffffd8")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame,text="Add",width=10,bg="#28a745",fg="white",font=("Verdana",10),command=self.add_employee).grid(row=0,column=0,padx=5)
        tk.Button(btn_frame,text="Update",width=10,bg="#007bff",fg="white",font=("Verdana",10),command=self.update_employee).grid(row=0,column=1,padx=5)
        tk.Button(btn_frame,text="Delete",width=10,bg="#dc3545",fg="white",font=("Verdana",10),command=self.delete_employee).grid(row=0,column=2,padx=5)
        tk.Button(btn_frame,text="Clear",width=10,bg="#6c757d",fg="white",font=("Verdana",10),command=self.clear_form).grid(row=0,column=3,padx=5)

        search_frame=tk.Frame(right_frame,bg="#ffffd8")
        search_frame.pack(fill="x",pady=10)

        tk.Label(search_frame,text="Search by Employee ID:",bg="#ffffd8",font=("Verdana",10)).pack(side="left",padx=10)
        tk.Entry(search_frame,textvariable=self.var_search,width=50).pack(side="left")
        tk.Button(search_frame,text="Search",bg="#fd7e14",fg="white",width=10,font=("Verdana",10),command=self.search).pack(side="left",padx=5)
        tk.Button(search_frame,text="Show All",bg="#6f42c1",fg="white",width=10,font=("Verdana",10),command=self.refresh_table).pack(side="left",padx=5)

        cols=("EMP ID","Name","Basic","TA","DA","Gross","PF","IT","NET")

        self.tree=ttk.Treeview(right_frame,columns=cols,show="headings")

        for c in cols:
            self.tree.heading(c,text=c)
            self.tree.column(c,width=100,anchor="center")

        self.tree.pack(fill="both",expand=True)
        self.tree.bind("<ButtonRelease-1>", self.on_row_select)

    def calculate(self):
        basic=float(self.var_basic.get())
        ta=round(basic*0.045,2)
        da=round(basic*0.05,2)
        gross=basic+ta+da
        pf=round(basic*0.055,2)
        it=round(basic*0.10,2) if basic>=10000 else 0.0
        net=gross-(pf+it)
        self.var_ta.set(f"{ta:.2f}")
        self.var_da.set(f"{da:.2f}")
        self.var_gross.set(f"{gross:.2f}")
        self.var_pf.set(f"{pf:.2f}")
        self.var_it.set(f"{it:.2f}")
        self.var_net.set(f"{net:.2f}")

    def add_employee(self):
        if not self.conn:
            return
        name=self.var_empname.get()
        self.calculate()
        vals=(
            name,
            float(self.var_basic.get()),
            float(self.var_ta.get()),
            float(self.var_da.get()),
            float(self.var_gross.get()),
            float(self.var_pf.get()),
            float(self.var_it.get()),
            float(self.var_net.get()),
            )

        cur=self.conn.cursor()
        cur.execute("INSERT INTO employees(empname,basic,ta,da,gross,pf,it,net) VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",vals)

        self.conn.commit()
        messagebox.showinfo("Success","Employee Added")
        self.refresh_table()
        
    def update_employee(self):
        if not self.var_empid.get():
            messagebox.showerror("Error", "Select an employee first")
            return

        self.calculate()

        cur = self.conn.cursor()
        cur.execute("""
            UPDATE employees 
            SET empname=%s,basic=%s,ta=%s,da=%s,gross=%s,pf=%s,it=%s,net=%s 
            WHERE empid=%s
        """, (
            self.var_empname.get(),
            self.var_basic.get(),
            self.var_ta.get(),
            self.var_da.get(),
            self.var_gross.get(),
            self.var_pf.get(),
            self.var_it.get(),
            self.var_net.get(),
            self.var_empid.get()
        ))

        self.conn.commit()
        messagebox.showinfo("Updated", "Employee Updated")

        self.refresh_table()
        self.clear_form()
        
    def delete_employee(self):
        if not self.var_empid.get():
            messagebox.showerror("Error", "Select an employee first")
            return

        if not messagebox.askyesno("Confirm", "Delete this employee?"):
            return

        cur = self.conn.cursor()
        cur.execute("DELETE FROM employees WHERE empid=%s", (self.var_empid.get(),))
        self.conn.commit()

        messagebox.showinfo("Deleted", "Employee Deleted")

        self.refresh_table()
        self.clear_form()
        
    def refresh_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        cur=self.conn.cursor()
        cur.execute("SELECT * FROM employees")
        
        rows=cur.fetchall()
        for r in rows:
            self.tree.insert("",tk.END,values=r)
            
    def search(self):
        term=self.var_search.get()
        
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        cur=self.conn.cursor()
        cur.execute("SELECT * FROM employees WHERE empid LIKE %s",(f"%{term}%",))
        
        rows=cur.fetchall()
        for r in rows:
            self.tree.insert("",tk.END,values=r)
            
    def on_row_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return

        vals = self.tree.item(selected, "values")
        if not vals:
            return

        self.var_empid.set(vals[0])
        self.var_empname.set(vals[1])
        self.var_basic.set(vals[2])
        self.var_ta.set(vals[3])
        self.var_da.set(vals[4])
        self.var_gross.set(vals[5])
        self.var_pf.set(vals[6])
        self.var_it.set(vals[7])
        self.var_net.set(vals[8])
            
        #self.calculate()
        
    def clear_form(self):
        
        self.var_empid.set("")
        self.var_empname.set("")
        self.var_basic.set("")
        self.var_ta.set("")
        self.var_da.set("")
        self.var_gross.set("")
        self.var_pf.set("")
        self.var_it.set("")
        self.var_net.set("")
        
    def on_close(self):
        if self.conn:
            self.conn.close()
        self.destroy()
        
        
if __name__ == "__main__":
    app = EMSApp()
    app.mainloop()


