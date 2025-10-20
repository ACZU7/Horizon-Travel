from flask import Flask, session, render_template, redirect, url_for, request, jsonify
from markupsafe import escape
import datetime

app = Flask(__name__)
app.secret_key = 'SecretString'
#https://flask.palletsprojects.com/en/1.1.x/config/#PERMANENT_SESSION_LIFETIME
#If session.permanent is true, the cookie’s expiration will be set this number 
# of seconds in the future. Can either be a datetime.timedelta or an int.
app.config['PERMANENT_SESSION_LIFETIME'] = datetime.timedelta(minutes=1)

itemlist = []

@app.route('/')
def index():   
   return render_template('shopping.html')

@app.route('/shoppingcart')
def shoppingcart():      
      if 'shopping_cart' in session:
         cart = session['shopping_cart']
         print(len(cart))
         #return 'Your shopping cart is: <br> ' + jsonify(cart)
         return render_template('shoppingcart.html', items=cart)

      return '<h1> Shopping cart is empty! </h1> ' \
      '<p> Go to <a href="/">Shopping page </a> '



@app.route('/additem', methods = ['GET', 'POST'])
def additem():
   if request.method == 'POST':
      item = request.form['item']

      if 'shopping_cart' in session:             
         session['shopping_cart']
         itemlist.append(item)
         #session['shopping_cart'].append(item)
         session['shopping_cart'] = itemlist      
         #session['shopping_cart'].append(item)
      else:
         session['shopping_cart'] = [] 
         itemlist.clear()     
         itemlist.append(item)
         #session['shopping_cart'].append(item)
         session['shopping_cart'] = itemlist
      
         #session['shopping_cart'].append(item)
      
         # Save the form data to the session object

      session.permanent = True
      # Since a mutable data type (list) is being modified, this change
      # is not automatically detected by the session object
      # Therefore, mark the session object as modified
      session.modified = True

      return 'item added to cart... <br>' \
         'Add more items <a href="/"> here </a> <br>' \
            'See your shopping cart <a href="/shoppingcart"> here </a> <br>' \
               'Delete shopping cart <a href="/deleteshoppingcart"> here </a> <br>'

   
@app.route('/deleteshoppingcart')
def deletecart():
   # remove the username from the session if it is there
   session.pop('shopping_cart', None)
   itemlist.clear()
   # session.clear() can also be used to clear all session variables
   return '<h1> Shopping cart deleted! </h1> ' \
       'See your shopping cart <a href="/shoppingcart"> here </a> <br>' \
         '<p> Go to <a href="/">Shopping page </a> '
   

if __name__ == '__main__':
   app.run(port = 5001, debug = True)
   
