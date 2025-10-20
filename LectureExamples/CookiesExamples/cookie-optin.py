from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index-cookie-optin.html')

@app.route('/about')
def about():
    cookies_accepted = request.cookies.get('cookies_accepted')
    if cookies_accepted:
        return "About page - Cookies accepted!"
    else:
        return "About page - Cookies not accepted."

if __name__ == '__main__':
    app.run(debug=True)
