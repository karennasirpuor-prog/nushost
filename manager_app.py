import sys,json,os
import requests
from PySide6.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QTableWidget,QTableWidgetItem,QMessageBox,QInputDialog,QLineEdit,QDialog,QFormLayout
from PySide6.QtCore import Qt

class Api:
 def __init__(self,base,token):self.base=base.rstrip('/')+'/api/manager/';self.s=requests.Session();self.s.headers.update({'X-ARN-TOKEN':token})
 def get(self,name): 
  r=self.s.get(self.base+name+'/',timeout=20);r.raise_for_status();return r.json()
 def post(self,name,data):
  r=self.s.post(self.base+name+'/',json=data,timeout=20);r.raise_for_status();return r.json()

class ConnectDialog(QDialog):
 def __init__(self):
  super().__init__();self.setWindowTitle('اتصال به فروشگاه ARN');f=QFormLayout(self)
  self.url=QLineEdit('https://your-domain.com');self.token=QLineEdit();self.token.setEchoMode(QLineEdit.Password)
  f.addRow('آدرس سایت',self.url);f.addRow('توکن مدیریت',self.token)
  b=QPushButton('اتصال');b.clicked.connect(self.accept);f.addRow(b)
 def values(self):return self.url.text().strip(),self.token.text().strip()

class Main(QMainWindow):
 def __init__(self,api):
  super().__init__();self.api=api;self.setWindowTitle('ARN Manager');self.resize(1050,700)
  root=QWidget();layout=QVBoxLayout(root);self.setCentralWidget(root)
  title=QLabel('مدیریت بازار آنلاین ARN');title.setStyleSheet('font-size:24px;font-weight:700;color:#09275e;padding:12px')
  layout.addWidget(title)
  bar=QHBoxLayout()
  for label,fn in [('داشبورد',self.dashboard),('محصولات',self.products),('سفارش‌ها',self.orders),('تبلیغات',self.ads),('فروشندگان',self.vendors),('تنظیم API',self.settings)]:
   b=QPushButton(label);b.clicked.connect(fn);bar.addWidget(b)
  layout.addLayout(bar);self.info=QLabel('برای دریافت اطلاعات یکی از بخش‌ها را انتخاب کنید.');layout.addWidget(self.info)
  self.table=QTableWidget();layout.addWidget(self.table);self.dashboard()
 def fail(self,e):QMessageBox.critical(self,'خطا',str(e))
 def load(self,rows):
  if not rows:self.table.setRowCount(0);self.table.setColumnCount(0);return
  keys=list(rows[0]);self.table.setColumnCount(len(keys));self.table.setHorizontalHeaderLabels(keys);self.table.setRowCount(len(rows))
  for i,row in enumerate(rows):
   for j,k in enumerate(keys):self.table.setItem(i,j,QTableWidgetItem(str(row.get(k,''))))
  self.table.resizeColumnsToContents()
 def dashboard(self):
  try:
   d=self.api.get('dashboard');self.info.setText(' | '.join(f'{k}: {v}' for k,v in d.items()));self.load([])
  except Exception as e:self.fail(e)
 def products(self):
  try:
   d=self.api.get('products');self.info.setText('محصولات');self.load(d['items'])
   b=QPushButton('افزودن محصول');b.clicked.connect(self.add_product);self.statusBar().addPermanentWidget(b)
  except Exception as e:self.fail(e)
 def add_product(self):
  try:
   cats=self.api.get('categories')['items']
   if not cats:raise Exception('ابتدا یک دسته‌بندی در دیتابیس ایجاد کنید.')
   title,ok=QInputDialog.getText(self,'محصول جدید','نام محصول:')
   if not ok or not title:return
   price,ok=QInputDialog.getInt(self,'قیمت','قیمت به تومان:',100000,0)
   if not ok:return
   stock,ok=QInputDialog.getInt(self,'موجودی','تعداد:',1,0)
   if not ok:return
   cat_id,ok=QInputDialog.getItem(self,'دسته‌بندی','دسته‌بندی:',[f"{c['id']} - {c['title']}" for c in cats],0,False)
   if not ok:return
   self.api.post('products',{'title':title,'price':price,'stock':stock,'category_id':int(cat_id.split(' - ')[0])});self.products()
  except Exception as e:self.fail(e)
 def selected_id(self):
  row=self.table.currentRow()
  if row<0:raise Exception('ابتدا یک ردیف انتخاب کنید.')
  return int(self.table.item(row,0).text())
 def orders(self):
  try:
   d=self.api.get('orders');self.info.setText('برای تغییر وضعیت، سفارش را انتخاب کنید.');self.load(d['items'])
   b=QPushButton('تغییر وضعیت سفارش');b.clicked.connect(self.change_order);self.statusBar().addPermanentWidget(b)
  except Exception as e:self.fail(e)
 def change_order(self):
  try:
   oid=self.selected_id();status,ok=QInputDialog.getItem(self,'وضعیت سفارش','وضعیت:', ['new','preparing','sent','delivered','cancelled'],0,False)
   if ok:self.api.post('orders',{'id':oid,'status':status});self.orders()
  except Exception as e:self.fail(e)
 def ads(self):
  try:
   d=self.api.get('ads');self.info.setText('درخواست تبلیغ را انتخاب و تأیید یا رد کنید.');self.load(d['items'])
   for label,status in [('تأیید تبلیغ','approved'),('رد تبلیغ','rejected')]:
    b=QPushButton(label);b.clicked.connect(lambda checked=False,s=status:self.ad_status(s));self.statusBar().addPermanentWidget(b)
  except Exception as e:self.fail(e)
 def ad_status(self,status):
  try:self.api.post('ads',{'id':self.selected_id(),'status':status});self.ads()
  except Exception as e:self.fail(e)
 def vendors(self):
  try:
   d=self.api.get('vendors');self.info.setText('فروشندگان');self.load(d['items'])
   b=QPushButton('تأیید فروشنده انتخاب‌شده');b.clicked.connect(self.approve_vendor);self.statusBar().addPermanentWidget(b)
  except Exception as e:self.fail(e)
 def approve_vendor(self):
  try:self.api.post('vendors',{'id':self.selected_id(),'approved':True});self.vendors()
  except Exception as e:self.fail(e)
 def settings(self):
  try:
   d=self.api.get('settings');self.info.setText('کلیدهای ذخیره‌شده رمزنگاری‌شده');self.load(d['items'])
   keys=['ZIBAL_MERCHANT','SMS_API_KEY','SMS_API_URL','SMS_SENDER']
   key,ok=QInputDialog.getItem(self,'تنظیم اتصال','نوع کلید:',keys,0,False)
   if not ok:return
   val,ok=QInputDialog.getText(self,'مقدار کلید','مقدار را وارد کنید:',QLineEdit.Password if 'KEY' in key or 'MERCHANT' in key else QLineEdit.Normal)
   if ok and val:self.api.post('settings',{'key':key,'value':val});self.settings()
  except Exception as e:self.fail(e)

if __name__=='__main__':
 app=QApplication(sys.argv);dlg=ConnectDialog()
 if dlg.exec()!=QDialog.Accepted:sys.exit(0)
 url,token=dlg.values()
 if not url or not token:QMessageBox.warning(None,'خطا','آدرس و توکن لازم است.');sys.exit(1)
 try:
  api=Api(url,token);api.get('dashboard')
 except Exception as e:QMessageBox.critical(None,'اتصال ناموفق',str(e));sys.exit(1)
 win=Main(api);win.show();sys.exit(app.exec())
