from flask import Flask, render_template, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = "This is my super secret key"  # Required to securely sign session cookies

@app.route('/')
def home():
    user = session.get('username')
    role = session.get('role')
    return render_template('index.html', user=user, role=role)

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    session['username'] = username  # Store in Flask session
    session['role'] = 'Tutor' # hard coded, but can be dynamic
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    session.pop('username', None)  # Remove user from session
    session.pop('role', None)  # Remove role from session
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
