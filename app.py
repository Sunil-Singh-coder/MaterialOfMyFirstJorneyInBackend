from flask import Flask,render_template,request,redirect,session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
import math
# from flask_mail import Mail,Message
# json is use to make your url to be configrable
import json 

# how to  raed content from JSON  file
with open ("config.json","r") as f:
    # store into variable
    param=json.load(f)["key"]

app= Flask(__name__)
# use to define the session for user
app.secret_key="1221212d"
app.config["UPLOAD_FOLDER"]=param["upload-location"]
# Emial config for message passing between user and developer 
# app.config['MAIL_SERVER'] = 'smtp.gmail.com'
# app.config['MAIL_PORT'] = 465
# app.config['MAIL_USE_SSL'] = True
# app.config['MAIL_USERNAME'] = param["gmail-user"]
# app.config['MAIL_PASSWORD'] = param["gmail-password"]  # 🔴 NOT your Gmail password!
# mail=Mail(app)

# this uri help in which path is mysql database pip install pymysql
app.config['SQLALCHEMY_DATABASE_URI'] = param["local_uri"]
# app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/signinfo'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# app.config['SQLALCEMY_DATABASE_URI']='mysql://root:@localhost/contact'
db=SQLAlchemy(app)



    
# Create a structure of data base
class Contact(db.Model):
    # emailid,contactno,yourqueries
    sno=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(20),unique=True)
    emailid=db.Column(db.String(20),nullable=False)
    contactno=db.Column(db.String(20),nullable=False)
    yourqueries=db.Column(db.String(50),nullable=False)

# structure of index page layout
class post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email=db.Column(db.String(80))
    password=db.Column(db.String((20)))

# data base struture for show my content which are already save in data base 
class Content(db.Model):
    sno=db.Column(db.Integer,primary_key=True ,autoincrement=True)
    tittle=db.Column(db.String(20),nullable=False)
    slug=db.Column(db.String(20),nullable=False)
    content=db.Column(db.String(200),nullable=False)
    img=db.Column(db.String(20),nullable=False)





@app.route('/', methods=['GET', 'POST'])
def Home():
    # Database se sabhi books fetch kar rahe hain
    books = Content.query.filter_by().all()

    # Pagination ke liye total pages nikalna
    # len(books) → total books ki count
    # param["no_of_books"] → ek page me kitni books dikhani hain
    # math.ceil() → result ko upar round karega
    last = math.ceil(len(books) / int(param["no_of_books"]))

    # URL query string se page number lena (?page=2)
    page = request.args.get('page')

    # Agar page number invalid hai ya nahi diya, to default 1 rakhna
    if not str(page).isnumeric():
        page = 1
    page = int(page)

    # Slice karke sirf current page ki books dikhana
    # Example: page=2, no_of_books=5 → books[5:10]
    books = books[(page - 1) * int(param["no_of_books"]) :
                  (page - 1) * int(param["no_of_books"]) + int(param["no_of_books"])]

    # Pagination ke liye Previous aur Next button ka link set karna
    if page == 1:
        prev = "#"  # First page par Previous disable
        next = "/?page=" + str(page + 1)  # Next page ka link
    elif page == last:
        prev = "/?page=" + str(page - 1)  # Previous page ka link
        next = "#"  # Last page par Next disable
    else:
        prev = "/?page=" + str(page - 1)  # Previous page ka link
        next = "/?page=" + str(page + 1)  # Next page ka link

           
    if(request.method=='POST'):   
        email=request.form.get('email')
        password=request.form.get('password')
        obj1=post(email=email,password=password)
        db.session.add(obj1)
        db.session.commit()
        
    return render_template("index.html" ,param=param,books=books,prev=prev,next=next)

@app.route('/about')
def Service():
    return render_template("about.html")

@app.route('/dashboard',methods=['GET','POST'])
def dashboard():
    if('user' in session and session['user']==param["admin-user"]):
             datas=Content.query.all()
             return render_template('dashboard.html',datas=datas)
    if request.method=='POST':
        username=request.form.get('email')
        password=request.form.get('password')
        if(username==param["admin-user"] and password==param["admin-password"]):
            #    assign the user for seesion you are login 
               session['user']=username
               datas=Content.query.all()
               return render_template('dashboard.html',datas=datas)
        else:
            return "your email is wrong"  
    return render_template("signin.html",param=param)

@app.route('/Delete/<string:slug>',methods=['GET'])
def Delete(slug):
  if('user' in session and session['user']==param["admin-user"]):
     data = Content.query.filter_by(slug=slug).first_or_404()
     db.session.delete(data)
     db.session.commit()
     return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.pop('user')
    return redirect('/dashboard')

#  file uploader 
@app.route('/uploader',methods=['POST','GET'])
def uploader():
  if('user' in session and session['user']==param["admin-user"]): 
    if(request.method=="POST"):
        f=request.files['file1']
        f.save(os.path.join(app.config["UPLOAD_FOLDER"],secure_filename(f.filename)))
        return "Upload successfully"

@app.route('/edit/<string:sno>',methods=['GET','POST'])
def edit(sno):
#    if sno!='0':
#       data=Content.query.filter_by(sno=sno).first()
#    else:
#        data=  
   if('user' in session and session['user']==param["admin-user"]):
       if(request.method=='POST'):   
           tittle=request.form.get('tittle')
           img=request.form.get('img')
           slug=request.form.get('slug')
           content=request.form.get('content')
           if sno=="add":
                ad=Content(tittle=tittle,slug=slug,content=content,img=img)
                db.session.add(ad)
                db.session.commit()
                return redirect('/dashboard')  
           else:
              ad=Content.query.filter_by(sno=sno).first()
              ad.tittle=tittle
              ad.content=content
              ad.img=img
              ad.slug=slug
              db.session.commit()
              return redirect('/dashboard')  
        # 
       return render_template('edit.html',sno=sno)     
   else:
       return redirect('/dashboard')   
           
      


@app.route('/contact',methods=['GET','POST'])
def contact():
    # pick data from user 
    if(request.method=="POST"):
        name=request.form.get('name')
        email=request.form.get('email')
        contactno=request.form.get('contactno')
        yourqueries=request.form.get('yourqueries')
        data=Contact(name=name,emailid=email,contactno=contactno,yourqueries=yourqueries) 
        db.session.add(data)   
        db.session.commit()

        # create a message we want to send developer from user
        # msg=Message( 
        #     subject="new message from "+ name ,
        #     sender=email,
        #     recipients=[param["user-gmail"]],
        #     body= yourqueries + "\n" + contactno
        # )
        # mail.send(msg)

        # message send to the user that you are login seccessfully
        # msg=Message(
        #     subject=" your  are successfully sumbit  your queries ",
        #     sender=param["gmail-user"],
        #     recipients =[email],
        #     # body =" hey" + name +" your are successfully login " +"\n" +"now you are raedy to go"
        #     body="you are successfully sumbit your queries "+ "\n" + "Your queries solve As soon as possible" 
        #     +"\n" + " please wait 2-3 days "
        # )
        # mail.send(msg) 
    return render_template("contact.html")


# how to show your content from database using slug 
@app.route('/content/<string:bookid>',methods=['GET'])
def content(bookid):
    book=Content.query.filter_by(slug=bookid).first()
    return render_template("post.html",book=book)


app.run(debug=True)