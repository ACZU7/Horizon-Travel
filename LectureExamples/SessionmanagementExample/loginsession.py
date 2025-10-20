from flask import Flask, render_template, session, redirect, url_for, request

"""
    1. A Flask's session object is used to store the username
    once the user logs in.
    
    2. The /login route renders a login form where users can 
    input their username. Once submitted, the username 
    is stored in the session and the user is redirected to 
    the / route (home page).
    
    3. The / route checks if the user is logged in by checking 
    if the 'username' key is present in the session. 
        3a. If the user is logged in, it renders the home page with 
        a welcome message displaying the username. 
        3b. If not, it redirects the user to the login page.
    
    4. The /logout route removes the 'username' key from the 
    session, effectively logging the user out, and redirects 
    them to the home page.
    
"""
    
app = Flask(__name__)
app.secret_key = b'_5#y2L"F4Q8z\n\xec]/' # Required to securely sign session cookies

@app.route('/')
def index():
    if 'username' in session:
        username = session['username']
        return render_template('home.html', username=username)
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['username'] = request.form['username'] # Store in Flask session
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index')) # Remove from Flask session

if __name__ == '__main__':
    app.run(debug=True)

  